"""Render the glossary as a PDF: cover, contents by category, then one entry per term.

Run it either through your package (as before) or directly:

    python glossary_tools/pdf.py                 # builds the PDF in the temp folder and opens it
    python glossary_tools/pdf.py --out glossary.pdf
    python glossary_tools/pdf.py "C:/path/to/glossary" --approved-only

Needs:  pip install reportlab pyyaml
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime
from html import escape
from pathlib import Path
from types import SimpleNamespace

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

try:
    from .core import Glossary
except ImportError:  # running this file directly instead of through the package
    Glossary = None

TITLE = "Spent Fuel Dissolution Glossary"
SUBTITLE = "EURAD-2 SAREC (WP8) · Amphos 21"
INITIAL_AUTHORS = "Stefanos Koutris and Silvia Alvarez Dias"
ACCENT = colors.HexColor("#1F4E79")
MUTED = colors.HexColor("#555555")


# ----------------------------------------------------------------------------
# Fonts: the built-in PDF fonts cannot draw subscripts (UO₂), Greek letters or arrows,
# they show up as black boxes. Use a Unicode TrueType font when one is installed.
# ----------------------------------------------------------------------------
_FONT_DIRS = [
    Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
    Path.home() / "AppData/Local/Microsoft/Windows/Fonts",
    Path("/usr/share/fonts/truetype/dejavu"),
    Path("/Library/Fonts"),
    Path("/System/Library/Fonts/Supplemental"),
]
_SANS_CANDIDATES = [  # regular, bold, italic, bold-italic
    ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans-Oblique.ttf", "DejaVuSans-BoldOblique.ttf"),
    ("segoeui.ttf", "segoeuib.ttf", "segoeuii.ttf", "segoeuiz.ttf"),
    ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"),
    ("calibri.ttf", "calibrib.ttf", "calibrii.ttf", "calibriz.ttf"),
]
_MONO_CANDIDATES = ["DejaVuSansMono.ttf", "consola.ttf", "cour.ttf"]


def _find(filename: str):
    for folder in _FONT_DIRS:
        path = folder / filename
        if path.is_file():
            return path
    return None


def _register_fonts():
    """Return (regular, bold, mono) font names, falling back to the built-in PDF fonts."""
    regular, bold, mono = "Helvetica", "Helvetica-Bold", "Courier"
    for files in _SANS_CANDIDATES:
        paths = [_find(f) for f in files]
        if all(paths):
            try:
                for name, path in zip(("GlossarySans", "GlossarySans-Bold", "GlossarySans-Italic",
                                       "GlossarySans-BoldItalic"), paths):
                    pdfmetrics.registerFont(TTFont(name, str(path)))
                pdfmetrics.registerFontFamily("GlossarySans", normal="GlossarySans", bold="GlossarySans-Bold",
                                              italic="GlossarySans-Italic", boldItalic="GlossarySans-BoldItalic")
                regular, bold = "GlossarySans", "GlossarySans-Bold"
                break
            except Exception:
                continue
    for filename in _MONO_CANDIDATES:
        path = _find(filename)
        if path:
            try:
                pdfmetrics.registerFont(TTFont("GlossaryMono", str(path)))
                mono = "GlossaryMono"
                break
            except Exception:
                continue
    return regular, bold, mono


FONT, FONT_BOLD, MONO = _register_fonts()

_base = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("title", _base["Title"], fontName=FONT_BOLD, fontSize=26, leading=32,
                            textColor=ACCENT, alignment=TA_CENTER),
    "subtitle": ParagraphStyle("subtitle", _base["Normal"], fontName=FONT, fontSize=13, textColor=MUTED,
                               alignment=TA_CENTER),
    "credits": ParagraphStyle("credits", _base["Normal"], fontName=FONT, fontSize=9.5, textColor=MUTED,
                              alignment=TA_CENTER),
    "h1": ParagraphStyle("h1", _base["Heading1"], fontName=FONT_BOLD, textColor=ACCENT, spaceBefore=6, spaceAfter=8),
    "h2": ParagraphStyle("h2", _base["Heading2"], fontName=FONT_BOLD, textColor=ACCENT, spaceBefore=10, spaceAfter=4),
    "term": ParagraphStyle(
        "term", _base["Heading3"], fontName=FONT_BOLD, fontSize=13,
        spaceBefore=10, spaceAfter=2, leftIndent=12, bulletIndent=0,
    ),
    "body": ParagraphStyle("body", _base["BodyText"], fontName=FONT, fontSize=9.5, leading=13),
    "small": ParagraphStyle("small", _base["BodyText"], fontName=FONT, fontSize=8.5, leading=11, textColor=MUTED),
    "detail": ParagraphStyle("detail", _base["BodyText"], fontName=FONT, fontSize=9.5, leading=13, textColor=MUTED),
    "label": ParagraphStyle("label", _base["BodyText"], fontName=FONT_BOLD, fontSize=8.5, leading=11),
    "toc1": ParagraphStyle("toc1", _base["Normal"], fontName=FONT_BOLD, fontSize=11, leading=16),
    "toc2": ParagraphStyle("toc2", _base["Normal"], fontName=FONT, fontSize=10, leading=14, leftIndent=14),
    "toc3": ParagraphStyle("toc3", _base["Normal"], fontName=FONT, fontSize=9.5, leading=13, leftIndent=28),
}


# ----------------------------------------------------------------------------
# Building blocks
# ----------------------------------------------------------------------------
def _md(text: str) -> str:
    """Format bold/code and line breaks in descriptions without rendering list bullets."""
    out = []
    for line in escape(text or "").strip().splitlines():
        line = line.strip()
        if line.startswith("- "):
            line = line[2:]
        line = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", line)
        line = re.sub(r"`(.+?)`", rf"<font face='{MONO}'>\1</font>", line)
        out.append(line)
    return "<br/>".join(out)


def _p(text, style="body"):
    return Paragraph(text, S[style])


def _order(cat: dict) -> float:
    """Sort key from a category's `order` field (missing or invalid goes last)."""
    try:
        return float(cat.get("order"))
    except (TypeError, ValueError):
        return 999


def _as_list(value) -> list:
    """None -> [], a list stays a list, anything else becomes a one-item list."""
    if value is None or value == "":
        return []
    return list(value) if isinstance(value, (list, tuple)) else [value]


def _d(item, key: str) -> dict:
    """Accept both `- label: x` (a dict) and `- x` (a plain string) for list entries."""
    return item if isinstance(item, dict) else {key: item}


def _t(value) -> str:
    return escape(str(value)) if value is not None else ""


def _rows(term: dict, names: dict[str, str]) -> list[list]:
    """Label/value rows of the details table of one term (only the fields that are filled)."""
    rows = []

    def add(label, value):
        if value:
            rows.append([_p(label, "label"), _p(value, "detail")])

    # Related terms lead the details section, immediately after the definition.
    def ref(tid):
        tid = str(tid or "")
        return _t(names.get(tid, tid)) + ("" if tid in names else " <i>(not written yet)</i>")

    related = {}
    for item in _as_list(term.get("related_terms")):
        r = _d(item, "id")
        relation = str(r.get("relation") or "")
        related.setdefault(relation, []).append(ref(r.get("id")))
    add("Related terms", ", ".join(
        f"{_t(relation) + ': ' if relation else ''}{{{', '.join(term_names)}}}"
        for relation, term_names in related.items()
    ))

    # Synonyms
    syn = []
    for item in _as_list(term.get("synonyms")):
        sy = _d(item, "label")
        extra = ", ".join(_t(x) for x in (sy.get("type"), sy.get("lang")) if x)
        if sy.get("label"):
            syn.append(_t(sy["label"]) + (f" <i>({extra})</i>" if extra else ""))
    add("Synonyms", "; ".join(syn))

    # Translations
    tr = term.get("translations")
    if isinstance(tr, dict):
        add("Translations", "; ".join(f"<b>{_t(k)}</b>: {_t(v)}" for k, v in tr.items() if v))
    else:
        add("Translations", "; ".join(_t(x) for x in _as_list(tr)))

    # Units
    u = term.get("units") if isinstance(term.get("units"), dict) else {}
    add("Unit", " / ".join(filter(None, [u.get("si") and f"SI: {_t(u['si'])}", u.get("db") and f"DB: {_t(u['db'])}"])))
    other = []
    for o in _as_list(u.get("other")):
        if isinstance(o, dict):
            other.append(f"{_t(o.get('unit'))} → {_t(o.get('to_db_unit'))}")
        else:
            other.append(_t(o))
    add("Other units", "; ".join(other))

    # Allowed values
    vals = []
    for item in _as_list(term.get("allowed_values")):
        v = _d(item, "value")
        vals.append(f"<b>{_t(v.get('value'))}</b>" + (f": {_t(v['definition'])}" if v.get("definition") else ""))
    add("Allowed values", "<br/>".join(vals))

    rng = term.get("typical_range") if isinstance(term.get("typical_range"), dict) else {}
    if rng.get("min") is not None or rng.get("max") is not None:
        span = f"{rng.get('min')} – {rng.get('max')} {u.get('db') or u.get('si') or ''} {rng.get('context') or ''}"
        add("Typical range", escape(span))

    # Formula
    add("Formula", f"<font face='{MONO}'>{_t(term['formula'])}</font>" if term.get("formula") else "")
    variables = []
    for item in _as_list(term.get("formula_variables")):
        v = _d(item, "symbol")
        variables.append(f"<font face='{MONO}'>{_t(v.get('symbol'))}</font>"
                         + (f": {_t(v['meaning'])}" if v.get("meaning") else "")
                         + (f" [{_t(v['unit'])}]" if v.get("unit") else ""))
    add("Variables", "<br/>".join(variables))

    # Database mapping
    db = []
    for item in _as_list(term.get("db_mapping")):
        if not isinstance(item, dict):
            db.append(_t(item))
            continue
        code = ".".join(str(x) for x in (item.get("table"), item.get("field")) if x)
        db.append(f"<font face='{MONO}'>{escape(code)}</font>"
                  + (f" — “{_t(item['excel_header'])}”" if item.get("excel_header") else "")
                  + (f" — {_t(item['note'])}" if item.get("note") else ""))
    add("Database", "<br/>".join(db))

    # Free-text lists
    add("Notes", "<br/>".join(_t(n) for n in _as_list(term.get("notes")) if n))
    add("Pitfalls", "<br/>".join(_t(n) for n in _as_list(term.get("pitfalls")) if n))
    add("Examples", "<br/>".join(
        _t(e.get("text") if isinstance(e, dict) else e) for e in _as_list(term.get("examples")) if e))

    # References
    refs = []
    for item in _as_list(term.get("references")):
        r = _d(item, "citation")
        refs.append(_t(r.get("citation") or r.get("id"))
                    + (f" doi:{_t(r['doi'])}" if r.get("doi") else "")
                    + (f" {_t(r['url'])}" if r.get("url") else "")
                    + (f" ({_t(r['pages'])})" if r.get("pages") else ""))
    add("References", "<br/>".join(x for x in refs if x.strip()))
    add("Standards", "; ".join(_t(x) for x in _as_list(term.get("standards"))))

    return rows


def _term_flowables(term: dict, names: dict[str, str]) -> list:
    label = escape(term["term"]) + (f"  <font color='#555555'>({escape(term['abbreviation'])})</font>"
                                    if term.get("abbreviation") else "")
    head = f"<u>{label}</u>"
    if term.get("status") == "deprecated":
        head += "  <font color='#B00020'>[deprecated"
        head += f", see {escape(names.get(term.get('replaced_by'), term.get('replaced_by') or ''))}]</font>"
    heading = Paragraph(f"<a name='{escape(str(term.get('id', '')))}'/>{head}", S["term"], bulletText="•")
    out = [heading]
    if term.get("description"):
        out += [
            _p(f"<b>Description:</b> {_md(term['description'])}"),
            HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#B8B8B8")),
            Spacer(1, 4),
        ]
    out += [_p(f"<b>Definition:</b> <i>{escape(str(term.get('definition') or ''))}</i>"), Spacer(1, 4)]
    rows = _rows(term, names)
    if rows:
        table = Table(rows, colWidths=[3.2 * cm, 13.3 * cm])
        table_style = [
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LINEBELOW", (0, 0), (-1, -2), 0.25, colors.HexColor("#DDDDDD")),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("TOPPADDING", (0, 0), (-1, -1), 3),
        ]
        if rows[0][0].getPlainText() == "Related terms":
            table_style.append(("LINEABOVE", (0, 0), (-1, 0), 0.5, colors.HexColor("#B8B8B8")))
        table.setStyle(TableStyle(table_style))
        out.append(table)
    intro_count = 5 if term.get("description") else 3
    return [KeepTogether(out[:intro_count]), *out[intro_count:], Spacer(1, 8)]


class _Doc(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        """Feed the table of contents with the category headings."""
        if isinstance(flowable, Paragraph) and flowable.style.name in ("h1", "h2"):
            level = 0 if flowable.style.name == "h1" else 1
            self.notify("TOCEntry", (level, flowable.getPlainText(), self.page))


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT, 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.2 * cm, TITLE)
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


# ----------------------------------------------------------------------------
# The PDF
# ----------------------------------------------------------------------------
def build_pdf(g: Glossary, out: Path, include_drafts: bool = True) -> Path:
    """Write the glossary to out (PDF). Categories by `order`, terms alphabetically inside each one."""
    terms = {tid: t for tid, t in g.terms.items() if include_drafts or t.get("status") == "approved"}
    names = {tid: t["term"] for tid, t in terms.items()}
    story = [Spacer(1, 7 * cm), _p(TITLE, "title"), Spacer(1, 5),
             _p(f"Initial authors: {escape(INITIAL_AUTHORS)}", "credits"), Spacer(1, 10),
             _p(SUBTITLE, "subtitle"), Spacer(1, 6),
             _p(f"{len(terms)} terms · {len(g.categories)} categories · {date.today().isoformat()}", "subtitle"),
             PageBreak(), Paragraph("Contents", ParagraphStyle("contents", S["h1"]))]   # not listed in itself
    toc = TableOfContents()
    toc.levelStyles = [S["toc1"], S["toc2"], S["toc3"]]
    story += [toc, PageBreak()]

    def children_of(path: str) -> list[str]:
        kids = [p for p in g.categories if "/" in p and p.rsplit("/", 1)[0] == path]
        return sorted(kids, key=lambda p: (_order(g.categories[p]), p))

    def walk(path: str, depth: int):
        cat = g.categories[path]
        story.append(_p(escape(str(cat.get("name") or path)), "h1" if depth == 0 else "h2"))
        if cat.get("description"):
            story.append(_p(escape(str(cat["description"])), "small"))
        inside = sorted((t for t in terms.values() if t.get("category") == path), key=lambda t: t["term"].lower())
        if not inside and not children_of(path):
            story.append(_p("<i>No terms yet.</i>", "small"))
        for t in inside:
            story.extend(_term_flowables(t, names))
        for child in children_of(path):
            walk(child, depth + 1)

    tops = sorted((p for p in g.categories if "/" not in p), key=lambda p: (_order(g.categories[p]), p))
    for i, top in enumerate(tops):
        if i:
            story.append(PageBreak())
        walk(top, 0)

    out.parent.mkdir(parents=True, exist_ok=True)
    doc = _Doc(str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm,
               bottomMargin=2 * cm, title=TITLE, author=INITIAL_AUTHORS, subject=SUBTITLE)
    doc.multiBuild(story, onFirstPage=lambda c, d: None, onLaterPages=_footer)
    return out


# ----------------------------------------------------------------------------
# Running this file directly (does not need the rest of the package)
# ----------------------------------------------------------------------------
def _pretty(key: str) -> str:
    return key.replace("-", " ").replace("_", " ").strip().capitalize()


_TOP_KEY = re.compile(r"^([A-Za-z_][\w-]*):(?:[ \t]+(.*))?$")
_BLOCK_MARKERS = {">", ">-", ">+", "|", "|-", "|+"}


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _join_block(parts: list[str], literal: bool) -> str:
    """Join continuation lines: keep line breaks for `|`, fold them for everything else."""
    if literal:
        return "\n".join(parts).strip()
    paragraphs, current = [], []
    for part in parts:
        if part.strip():
            current.append(part.strip())
        elif current:
            paragraphs.append(" ".join(current))
            current = []
    if current:
        paragraphs.append(" ".join(current))
    return "\n\n".join(paragraphs)


def _lenient_fields(text: str) -> dict:
    """Fallback for files with YAML errors: read the top-level text fields and the citations."""
    lines = text.splitlines()
    fields, key, first, parts, literal = {}, None, "", [], False

    def flush():
        if key is not None:
            body = _join_block(parts, literal)
            separator = "\n" if literal and first and body else " " if first and body else ""
            fields[key] = (first + separator + body).strip()

    for line in lines:
        if line.startswith("#"):
            continue
        m = _TOP_KEY.match(line.rstrip())
        if m:
            flush()
            key, rest = m.group(1), (m.group(2) or "").strip()
            literal = rest.startswith("|")
            first = "" if rest in _BLOCK_MARKERS else _unquote(rest)
            parts = []
        elif key is not None and (line.startswith((" ", "\t")) or not line.strip()):
            parts.append(line)
    flush()
    keep = {"id", "term", "abbreviation", "category", "status", "name", "description", "definition",
            "formula", "updated", "order"}
    fields = {k: v for k, v in fields.items() if k in keep}   # list fields cannot be recovered reliably

    citations = []
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)(?:-\s+)?citation:[ \t]*(.*)$", line)
        if not m:
            continue
        key_indent = len(line) - len(line.lstrip(" -"))
        pieces = [] if m.group(2).strip() in _BLOCK_MARKERS else [_unquote(m.group(2))]
        for nxt in lines[i + 1:]:
            if not nxt.strip():
                continue
            if len(nxt) - len(nxt.lstrip()) <= key_indent:
                break
            pieces.append(nxt.strip())
        citation = " ".join(" ".join(pieces).split())
        if citation:
            citations.append({"citation": citation})
    fields["references"] = citations
    return fields


_BLOCK_START = re.compile(r"^[A-Za-z_][\w-]*:[ \t]*[>|][+-]?[ \t]*(#.*)?$")
_TOP_LEVEL = re.compile(r"^[A-Za-z_][\w-]*:(\s|$)")


def _reindent_blocks(text: str) -> str:
    """
    Repair a very common mistake: the text under `description: |` (or `>-`) has lines that are
    indented differently from the rest of the block, which breaks the whole file.
    Every line between a block key and the next top-level key is re-indented to 2 spaces.
    """
    out, in_block = [], False
    for line in text.splitlines():
        if in_block:
            if _TOP_LEVEL.match(line) or line.startswith("#"):
                in_block = False
            else:
                out.append("  " + line.strip() if line.strip() else "")
                continue
        out.append(line)
        if _BLOCK_START.match(line):
            in_block = True
    return "\n".join(out) + "\n"


_TOP_KEYS = {
    "related_terms", "formula", "formula_variables", "units", "references", "authors", "reviewers",
    "created", "updated", "notes", "pitfalls", "tags", "synonyms", "translations", "allowed_values",
    "typical_range", "db_mapping", "examples", "standards", "replaced_by", "abbreviation", "status",
}
_INDENTED_KEY = re.compile(r"^(\s+)([A-Za-z_][\w-]*):(\s|$)")


def _dedent_stray_keys(text: str):
    """
    Repair another common mistake: a whole section (e.g. `related_terms:` with its items) is indented
    too far, so it is not recognised as a top-level field. Move the key and its items back to column 0.
    Returns (fixed_text, list of descriptions of what was moved).
    """
    lines = text.splitlines()
    fixed, i = [], 0
    out = []
    while i < len(lines):
        line = lines[i]
        m = _INDENTED_KEY.match(line)
        if m and m.group(2) in _TOP_KEYS and "\t" not in m.group(1):
            n = len(m.group(1))
            fixed.append(f"'{m.group(2)}' (line {i + 1}) was indented by {n} spaces")
            out.append(line[n:])
            i += 1
            while i < len(lines):
                nxt = lines[i]
                stripped = nxt.strip()
                indent = len(nxt) - len(nxt.lstrip(" "))
                if stripped and not stripped.startswith("#") and indent <= n:
                    break
                out.append(nxt[min(n, indent):] if stripped else nxt)
                i += 1
            continue
        out.append(line)
        i += 1
    return "\n".join(out) + "\n", fixed


def _read_yaml(path: Path):
    """Return (data or None, warning or None). Repairs or reads leniently when the YAML is broken."""
    import yaml

    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")

    def first_doc(src):
        docs = [d for d in yaml.safe_load_all(src) if d is not None]
        return docs[0] if docs else None

    try:
        return first_doc(text), None
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        lines = text.splitlines()
        line_no = mark.line + 1 if mark else 0
        snippet = repr(lines[mark.line][:60]) if mark and mark.line < len(lines) else ""
        error = f"YAML error at line {line_no}: {getattr(exc, 'problem', exc)}"
        if snippet:
            error += f" -> {snippet}"

    # 1) a section such as `related_terms:` indented too far
    dedented, moved = _dedent_stray_keys(text)
    if moved:
        for candidate in (dedented, _reindent_blocks(dedented)):
            try:
                return first_doc(candidate), f"{error}  [fixed automatically: {'; '.join(moved)}. Please fix the file]"
            except yaml.YAMLError:
                continue

    # 2) wrongly indented text inside a description/definition block
    try:
        return first_doc(_reindent_blocks(text)), f"{error}  [indentation fixed automatically, please fix the file]"
    except yaml.YAMLError:
        pass

    # 3) last resort: read only the plain text fields
    data = _lenient_fields(text)
    if data.get("term") or data.get("name"):
        return data, f"{error}  [read in forgiving mode, lists such as synonyms may be missing]"
    return None, error


def _load_from_folder(root: Path):
    """Minimal loader: the folder of a term file decides its category."""
    categories, terms, warnings = {}, {}, []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".yaml", ".yml")):
        rel = path.relative_to(root)
        folder = "/".join(rel.parts[:-1])
        data, warning = _read_yaml(path)
        if warning:
            warnings.append(f"{rel}: {warning}")
        if not isinstance(data, dict):
            continue

        stem = path.stem.lower()
        is_category = stem == "category" or stem.startswith("_category") or (
            not data.get("term") and data.get("name") and "description" in data)
        if is_category:
            if folder:
                categories[folder] = {
                    "name": " ".join(str(data.get("name") or _pretty(folder.split("/")[-1])).split()),
                    "description": " ".join(str(data.get("description") or "").split()),
                    "order": data.get("order"),
                }
            continue

        if not data.get("term"):
            warnings.append(f"{rel}: no 'term' field, skipped")
            continue
        data.setdefault("id", path.stem)
        data["category"] = folder or str(data.get("category") or "uncategorised")
        terms[str(data["id"])] = data

    # every category (and its parents) must exist
    for cat in {t["category"] for t in terms.values()} | set(categories):
        parts = cat.split("/")
        for i in range(1, len(parts) + 1):
            path = "/".join(parts[:i])
            categories.setdefault(path, {"name": _pretty(parts[i - 1]), "description": "", "order": None})
    return SimpleNamespace(terms=terms, categories=categories, warnings=warnings)


def _open(path: Path):
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.run(["open", str(path)], check=True)
        else:
            subprocess.run(["xdg-open", str(path)], check=True)
    except Exception as exc:
        print(f"[WARN] Could not open the PDF automatically: {exc}")


def main():
    default_root = Path(__file__).resolve().parent.parent / "glossary"
    parser = argparse.ArgumentParser(description="Build the glossary PDF.")
    parser.add_argument("root", nargs="?", default=str(default_root), help="glossary folder")
    parser.add_argument("--out", help="where to save the PDF (default: temp folder, then opened)")
    parser.add_argument("--approved-only", action="store_true", help="leave out draft terms")
    args = parser.parse_args()

    root = Path(args.root)
    if not root.is_dir():
        sys.exit(f"Folder not found: {root}")
    g = _load_from_folder(root)
    if not g.terms:
        sys.exit(f"No term files found under {root}")

    out = Path(args.out) if args.out else Path(tempfile.gettempdir()) / (
        f"glossary_{datetime.now():%Y%m%d_%H%M%S}.pdf")
    build_pdf(g, out, include_drafts=not args.approved_only)
    print(f"{len(g.terms)} terms, {len(g.categories)} categories -> {out}")
    if g.warnings:
        print("\nFiles that need attention:")
        for w in g.warnings:
            print(f"  - {w}")
    if not args.out:
        _open(out)


if __name__ == "__main__":
    main()
