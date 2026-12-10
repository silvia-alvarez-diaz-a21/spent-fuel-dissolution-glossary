"""
Read all glossary YAML files and show them in Excel, grouped by category:

    Category name                <- shown once
    category description         <- from the category's _category.yaml
    Term | Meaning | Source     <- one row per term in that category

Categories are ordered by the `order` field of their category file.
Nothing is saved in your project folders: the spreadsheet is created in the
system temp folder and opened straight away in your default spreadsheet app.

Usage (Git Bash, PowerShell, or any terminal):
    pip install pyyaml openpyxl
    python glossary_tools/glossary_table.py
    python glossary_tools/glossary_table.py "C:/path/to/glossary"
"""

import argparse
import math
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import yaml

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
except ImportError:
    sys.exit("openpyxl is missing. Run:  python -m pip install openpyxl")

DEFAULT_ROOT = r"C:\Users\stefanos.kourtis\spent-fuel-dissolution-glossary\glossary"
HEADERS = ["Term", "Meaning", "Source"]
COL_WIDTHS = (30, 85, 60)

# Plain, neutral look (greys only)
HEADER_FILL = "D9D9D9"
BAND_FILL = "F2F2F2"
BORDER_COLOR = "D0D0D0"


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def clean(text) -> str:
    """Collapse whitespace/newlines into single spaces."""
    if text is None:
        return ""
    return " ".join(str(text).split())


def pretty(key: str) -> str:
    return key.replace("-", " ").replace("_", " ").strip().capitalize()


def format_sources(references) -> str:
    """Join all reference citations of a term into one string."""
    sources = []
    for ref in references or []:
        if isinstance(ref, dict):
            citation = clean(ref.get("citation")) or clean(ref.get("id"))
        else:
            citation = clean(ref)
        if citation:
            sources.append(citation)
    return " | ".join(sources)


def to_order(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 999


# ----------------------------------------------------------------------------
# Reading YAML (strict first, then a forgiving fallback for broken files)
# ----------------------------------------------------------------------------
TOP_KEY = re.compile(r"^([A-Za-z_][\w-]*):(?:[ \t]+(.*))?$")
BLOCK_MARKERS = {">", ">-", ">+", "|", "|-", "|+"}


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def lenient_fields(text: str) -> dict:
    """
    Very forgiving reader used only when real YAML parsing fails
    (e.g. an unquoted colon inside a definition). It pulls out the top-level
    keys as plain text and every `citation:` found anywhere in the file.
    """
    lines = text.splitlines()
    fields = {}
    key, parts = None, []

    def flush():
        if key is not None:
            fields[key] = clean(" ".join(p for p in parts if p))

    for line in lines:
        if line.startswith("#"):
            continue
        m = TOP_KEY.match(line.rstrip())
        if m:
            flush()
            key = m.group(1)
            rest = (m.group(2) or "").strip()
            parts = [] if rest in BLOCK_MARKERS else [_unquote(rest)]
        elif key is not None and (line.startswith((" ", "\t")) or not line.strip()):
            parts.append(line.strip())
    flush()

    # citations (they live inside the `references:` list)
    citations = []
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)(?:-\s+)?citation:[ \t]*(.*)$", line)
        if not m:
            continue
        key_indent = len(line) - len(line.lstrip(" -"))
        pieces = [] if m.group(2).strip() in BLOCK_MARKERS else [_unquote(m.group(2))]
        for nxt in lines[i + 1:]:
            if not nxt.strip():
                continue
            indent = len(nxt) - len(nxt.lstrip())
            if indent <= key_indent:
                break
            pieces.append(nxt.strip())
        citation = clean(" ".join(pieces))
        if citation:
            citations.append({"citation": citation})
    fields["references"] = citations
    return fields


def read_yaml(path: Path):
    """Return (data_or_None, warning_or_None)."""
    raw = path.read_bytes()
    warning = None
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
        warning = "file is not UTF-8 (read as Windows-1252); re-save it as UTF-8"

    def first_doc(src):
        docs = [d for d in yaml.safe_load_all(src) if d is not None]
        return docs[0] if docs else None

    try:
        return first_doc(text), warning
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        where = f"line {mark.line + 1}" if mark else "unknown line"
        error = f"YAML error at {where}: {getattr(exc, 'problem', exc)}"

    if "\t" in text:
        try:
            return first_doc(text.replace("\t", "  ")), f"{error} (tabs found, read anyway)"
        except yaml.YAMLError:
            pass

    data = lenient_fields(text)
    if data.get("term") or data.get("name") or data.get("id"):
        return data, f"{error}  -> read in forgiving mode, please fix the file"
    return None, error


# ----------------------------------------------------------------------------
# Collecting categories and terms
# ----------------------------------------------------------------------------
def looks_like_category_file(path: Path, data) -> bool:
    stem = path.stem.lower()
    if stem in ("category", "_category") or stem.startswith("_category"):
        return True
    return (
        isinstance(data, dict)
        and not data.get("term")
        and bool(data.get("name"))
        and "description" in data
    )


def load_groups(root: Path):
    """
    Return (groups, problems).
    groups: ordered list of dicts {id, name, description, order, terms[]}
    Each term is a tuple (term, meaning, source, failed).
    """
    categories = {}      # category id -> info
    key_to_id = {}       # id / folder name / display name (lowercase) -> category id
    raw_terms = []       # (rel path, folder, declared category, term, meaning, source, failed)
    problems = []

    files = sorted(
        p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".yaml", ".yml")
    )
    for path in files:
        rel = path.relative_to(root)
        folder = rel.parts[0] if len(rel.parts) > 1 else root.name

        data, warning = read_yaml(path)
        if warning:
            problems.append(f"{rel}: {warning}")

        if not isinstance(data, dict):
            if not path.stem.lower().startswith(("_category", "category")):
                raw_terms.append((rel, folder, "", f"[PARSE ERROR] {path.stem}", "", "", True))
            if warning is None:
                problems.append(f"{rel}: file is empty or not a key/value YAML")
            continue

        # ---- category description file ----
        if looks_like_category_file(path, data):
            cid = clean(data.get("id")) or folder
            categories[cid] = {
                "id": cid,
                "name": clean(data.get("name")) or pretty(cid),
                "description": clean(data.get("description")),
                "order": to_order(data.get("order")),
            }
            for k in (cid, folder, categories[cid]["name"]):
                key_to_id[k.lower()] = cid
            continue

        # ---- term file ----
        term = clean(data.get("term"))
        if not term:
            term = clean(data.get("id")) or path.stem
            problems.append(f"{rel}: no 'term' field, used '{term}' instead")
        raw_terms.append(
            (
                rel,
                folder,
                clean(data.get("category")),
                term,
                clean(data.get("definition")),
                format_sources(data.get("references")),
                False,
            )
        )

    groups = {cid: dict(info, terms=[]) for cid, info in categories.items()}
    warned = set()
    for rel, folder, declared, term, meaning, source, failed in raw_terms:
        in_subfolder = len(rel.parts) > 1
        folder_key = key_to_id.get(folder.lower(), folder)
        declared_key = key_to_id.get(declared.lower(), declared) if declared else ""

        # The folder decides the category. The `category` field is only used
        # for files that sit directly in the glossary root.
        if in_subfolder:
            key = folder_key
            if declared_key and declared_key != folder_key:
                problems.append(
                    f"{rel}: category field says '{declared}' but the file is in "
                    f"'{folder}', so it is listed under '{folder}'"
                )
        else:
            key = declared_key or folder_key

        if key not in groups:
            groups[key] = {
                "id": key,
                "name": pretty(key),
                "description": "",
                "order": 999,
                "terms": [],
            }
        if key not in categories and key not in warned:
            warned.add(key)
            problems.append(f"category '{key}': no category file found (no description shown)")
        groups[key]["terms"].append((term, meaning, source, failed))

    ordered = sorted(groups.values(), key=lambda g: (g["order"], g["name"].lower()))
    for g in ordered:
        g["terms"].sort(key=lambda t: t[0].lower())
    return ordered, problems


# ----------------------------------------------------------------------------
# Building the Excel sheet
# ----------------------------------------------------------------------------
def argb(color: str) -> str:
    """Excel colour with an explicit opaque alpha channel (some viewers need it)."""
    return "FF" + color


def fill(color: str) -> PatternFill:
    return PatternFill(fill_type="solid", start_color=argb(color), end_color=argb(color))


def font(color: str = "000000", **kwargs) -> Font:
    return Font(color=argb(color), **kwargs)


def estimate_height(text: str, chars_per_line: int, line_pt: float = 15.5, pad: float = 8) -> float:
    """Merged cells don't auto-fit in Excel, so estimate the row height ourselves."""
    lines = max(1, math.ceil(len(text) / chars_per_line))
    return lines * line_pt + pad


def build_workbook(groups, path: Path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Glossary"
    ws.sheet_view.showGridLines = False
    for col, width in zip("ABC", COL_WIDTHS):
        ws.column_dimensions[col].width = width

    thin = Side(style="thin", color=argb(BORDER_COLOR))
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    full_width_chars = int(sum(COL_WIDTHS) * 0.9)

    def paint_row(r, color):
        for c in (1, 2, 3):
            ws.cell(row=r, column=c).fill = fill(color)

    total_terms = sum(len(g["terms"]) for g in groups)

    # Row 1: title
    ws.merge_cells("A1:C1")
    ws["A1"] = f"Glossary  |  {total_terms} terms in {len(groups)} categories"
    ws["A1"].font = font("000000", size=14, bold=True)
    ws["A1"].alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 28

    # Row 2: column headers
    for i, text in enumerate(HEADERS, start=1):
        c = ws.cell(row=2, column=i, value=text)
        c.font = font("000000", bold=True)
        c.fill = fill(HEADER_FILL)
        c.alignment = Alignment(vertical="center", indent=1)
        c.border = border
    ws.row_dimensions[2].height = 22
    ws.freeze_panes = "A3"

    row = 3
    for g in groups:
        # Category name (shown once)
        n = len(g["terms"])
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
        band = ws.cell(row=row, column=1, value=f"{g['name']}  ({n} term{'s' if n != 1 else ''})")
        paint_row(row, BAND_FILL)
        band.font = font("000000", size=12, bold=True)
        band.alignment = Alignment(vertical="center", indent=1)
        ws.row_dimensions[row].height = 24
        row += 1

        # Category description
        if g["description"]:
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
            d = ws.cell(row=row, column=1, value=g["description"])
            d.font = font("595959", italic=True)
            d.alignment = Alignment(wrap_text=True, vertical="top", indent=1)
            ws.row_dimensions[row].height = estimate_height(g["description"], full_width_chars)
            row += 1

        # Terms
        if not g["terms"]:
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
            e = ws.cell(row=row, column=1, value="(no terms in this category yet)")
            e.font = font("808080", italic=True)
            e.alignment = Alignment(indent=1)
            row += 1
        for term, meaning, source, failed in g["terms"]:
            for col, value in enumerate((term, meaning, source), start=1):
                c = ws.cell(row=row, column=col, value=value)
                c.alignment = Alignment(wrap_text=True, vertical="top", indent=1 if col == 1 else 0)
                c.border = border
                if col == 1:
                    c.font = font("C00000" if failed else "000000", bold=True)
                elif col == 3:
                    c.font = font("595959", size=10)
            row += 1

        # Spacer between categories
        ws.row_dimensions[row].height = 12
        row += 1

    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(path)


# ----------------------------------------------------------------------------
# Opening the result
# ----------------------------------------------------------------------------
def open_file(path: Path):
    """Open the file with the default app (Excel)."""
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.run(["open", str(path)], check=True)
        else:
            subprocess.run(["xdg-open", str(path)], check=True)
    except Exception as exc:
        print(f"[WARN] Could not open the file automatically: {exc}")
        print(f"       It is here: {path}")


def main():
    parser = argparse.ArgumentParser(description="Show glossary terms in Excel.")
    parser.add_argument("root", nargs="?", default=DEFAULT_ROOT, help="glossary folder")
    args = parser.parse_args()

    root = Path(args.root)
    if not root.is_dir():
        sys.exit(f"Folder not found: {root}")

    groups, problems = load_groups(root)
    if not groups:
        sys.exit(f"No .yaml/.yml files found under {root}")

    print("Terms per category:")
    for g in groups:
        desc = "with description" if g["description"] else "NO description"
        print(f"  {g['name']}: {len(g['terms'])} terms ({desc})")
    print(f"\nTotal: {sum(len(g['terms']) for g in groups)} terms in {len(groups)} categories")

    if problems:
        print("\nFiles that need attention:")
        for p in problems:
            print(f"  - {p}")

    # Temp file with a unique name, so a previous copy still open in Excel never blocks it
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    tmp_path = Path(tempfile.gettempdir()) / f"glossary_table_{stamp}.xlsx"
    build_workbook(groups, tmp_path)
    print("\nOpening in Excel...")
    open_file(tmp_path)


if __name__ == "__main__":
    main()
