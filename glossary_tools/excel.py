"""Render the glossary as an Excel workbook (.xlsx).

Sheets:
    Overview    title, counts and the list of categories (each one links to its block in Glossary)
    Glossary    terms grouped by category: category band, its description, then Term | Definition |
                Related terms | Units | Sources (the layout of the original glossary_table.py)
    Terms       one row per term with every main field, as a filterable Excel table
    Relations   one row per relation between two terms; both terms link to their row in Glossary
    References  one row per reference, with a clickable DOI or URL

Categories follow `order` of their _category.yaml, terms are alphabetical inside each category.
"""

from __future__ import annotations

import math
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.worksheet.table import Table, TableStyleInfo

from .core import Glossary

TITLE = "Spent Fuel Dissolution Glossary"
SUBTITLE = "EURAD-2 SAREC (WP8) · Amphos 21"

NAVY = "1F4E79"      # same accent as the PDF
BLUE = "2E75B6"
BAND = "DEEAF6"
ZEBRA = "F5F8FC"
LINE = "C9D6E3"
MUTED = "595959"
STATUS_FILL = {"approved": "E2EFDA", "review": "FFF2CC", "draft": "F2F2F2", "deprecated": "F8CBAD"}

THIN = Side(style="thin", color=LINE)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BOTTOM = Border(bottom=Side(style="medium", color=NAVY))
WRAP = Alignment(wrap_text=True, vertical="top")


def _fill(color: str) -> PatternFill:
    return PatternFill("solid", start_color=color, end_color=color)


def _clean(value) -> str:
    return " ".join(str(value).split()) if value not in (None, "") else ""


def _order(cat: dict) -> float:
    try:
        return float(cat.get("order"))
    except (TypeError, ValueError):
        return 999.0


def _height(texts: list[tuple[str, float]], line: float = 15.0) -> float:
    """Rows with wrapped text do not auto-fit when written by openpyxl: estimate the height."""
    lines = max(max(1, math.ceil(len(t) / max(w * 1.1, 1))) + t.count("\n") for t, w in texts) if texts else 1
    return min(409, lines * line + 6)


def _units(t: dict) -> str:
    u = t.get("units") or {}
    parts = [f"SI: {u['si']}" if u.get("si") else "", f"DB: {u['db']}" if u.get("db") else ""]
    parts += [str(x) for x in u.get("other") or []]
    return "; ".join(p for p in parts if p)


def _sources(t: dict) -> str:
    out = []
    for r in t.get("references") or []:
        c = _clean(r.get("citation") if isinstance(r, dict) else r)
        if c:
            out.append(c)
    return "\n".join(out)


def _synonyms(t: dict) -> str:
    return "; ".join(_clean(s.get("label")) if isinstance(s, dict) else _clean(s) for s in t.get("synonyms") or [])


def _ordered(g: Glossary, terms: dict) -> list[tuple[str, dict, list[dict]]]:
    """(category path, category, terms) in listing order; sub-categories right after their parent."""
    def key(path: str):
        parts = path.split("/")
        return tuple((_order(g.categories.get("/".join(parts[:i + 1]), {})), parts[i]) for i in range(len(parts)))

    out = []
    for path in sorted(g.categories, key=key):
        inside = sorted((t for t in terms.values() if t.get("category") == path), key=lambda t: t["term"].lower())
        out.append((path, g.categories[path], inside))
    return out


def _header(ws, row: int, headers: list[str]) -> None:
    for col, text in enumerate(headers, 1):
        c = ws.cell(row=row, column=col, value=text)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = _fill(NAVY)
        c.alignment = Alignment(vertical="center", indent=1)
        c.border = BOX
    ws.row_dimensions[row].height = 22


def _widths(ws, widths: list[float]) -> None:
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _link(cell, location: str) -> None:
    """Link a cell to a place inside the workbook, e.g. 'Glossary'!A12."""
    cell.hyperlink = Hyperlink(ref=cell.coordinate, location=location, display=str(cell.value))
    cell.font = Font(color=BLUE, underline="single", bold=cell.font.bold)


def _page(ws, landscape: bool = True, title_rows: str | None = None) -> None:
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True
    ws.oddFooter.center.text = f"{TITLE} · &A · page &P of &N"
    if title_rows:
        ws.print_title_rows = title_rows


def _table(ws, ref: str, name: str) -> None:
    tab = Table(displayName=name, ref=ref)
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(tab)


def build_excel(g: Glossary, out: Path, include_drafts: bool = True) -> Path:
    terms = {tid: t for tid, t in g.terms.items() if include_drafts or t.get("status") == "approved"}
    groups = _ordered(g, terms)
    wb = Workbook()

    # ---- Glossary (built first: the other sheets link to its rows) -----------------------------
    ov = wb.active
    ov.title = "Overview"
    gs = wb.create_sheet("Glossary")
    gs.sheet_view.showGridLines = False
    widths = [30, 70, 38, 22, 55]
    _widths(gs, widths)
    gs.merge_cells("A1:E1")
    gs["A1"] = TITLE
    gs["A1"].font = Font(size=16, bold=True, color=NAVY)
    gs.row_dimensions[1].height = 30
    _header(gs, 2, ["Term", "Definition", "Related terms", "Units", "Sources"])
    gs.freeze_panes = "A3"

    term_row: dict[str, int] = {}
    cat_row: dict[str, int] = {}
    row = 3
    for path, cat, inside in groups:
        depth = path.count("/")
        name = _clean(cat.get("name")) or path
        gs.merge_cells(start_row=row, start_column=1, end_row=row, end_column=5)
        n = len(inside)
        c = gs.cell(row=row, column=1, value=f"{name}  ({n} term{'s' if n != 1 else ''})")
        c.font = Font(size=13 if depth == 0 else 11, bold=True, color=NAVY)
        c.alignment = Alignment(vertical="center", indent=1 + 2 * depth)
        for col in range(1, 6):
            gs.cell(row=row, column=col).fill = _fill(BAND)
            gs.cell(row=row, column=col).border = BOTTOM
        gs.row_dimensions[row].height = 26
        cat_row[path] = row
        row += 1
        desc = _clean(cat.get("description"))
        if desc:
            gs.merge_cells(start_row=row, start_column=1, end_row=row, end_column=5)
            d = gs.cell(row=row, column=1, value=desc)
            d.font = Font(italic=True, color=MUTED)
            d.alignment = Alignment(wrap_text=True, vertical="top", indent=1)
            gs.row_dimensions[row].height = _height([(desc, sum(widths))])
            row += 1
        if not inside:
            empty = gs.cell(row=row, column=1, value="(no terms in this category yet)")
            empty.font = Font(italic=True, color="808080")
            row += 1
        for i, t in enumerate(inside):
            term_row[t["id"]] = row
            label = t["term"] + (f" ({t['abbreviation']})" if t.get("abbreviation") else "")
            related = "\n".join(f"{r.get('relation', 'related-to')}: {terms[r['id']]['term']}"
                                for r in t.get("related_terms") or [] if r.get("id") in terms)
            values = [label, _clean(t.get("definition")), related, _units(t), _sources(t)]
            for col, v in enumerate(values, 1):
                c = gs.cell(row=row, column=col, value=v)
                c.alignment = Alignment(wrap_text=True, vertical="top", indent=1 if col == 1 else 0)
                c.border = BOX
                if i % 2:
                    c.fill = _fill(ZEBRA)
                if col == 1:
                    c.font = Font(bold=True)
                elif col in (3, 5):
                    c.font = Font(size=9, color=MUTED)
            gs.row_dimensions[row].height = _height(list(zip(values, widths)))
            row += 1
        row += 1
    _page(gs, title_rows="2:2")

    def loc(tid: str) -> str:
        return f"'Glossary'!A{term_row[tid]}"

    # ---- Overview ------------------------------------------------------------------------------
    ov.sheet_view.showGridLines = False
    _widths(ov, [4, 42, 12, 70])
    ov["B2"] = TITLE
    ov["B2"].font = Font(size=22, bold=True, color=NAVY)
    ov["B3"] = SUBTITLE
    ov["B3"].font = Font(size=12, color=MUTED)
    counts = {}
    for t in terms.values():
        counts[t.get("status", "draft")] = counts.get(t.get("status", "draft"), 0) + 1
    ov["B4"] = (f"{len(terms)} terms · {len(g.categories)} categories · generated {date.today().isoformat()}"
                + ("" if include_drafts else " · approved terms only"))
    ov["B4"].font = Font(italic=True, color=MUTED)
    ov.row_dimensions[2].height = 34

    _header_at = 6
    for col, text in enumerate(["Category", "Terms", "Description"], 2):
        c = ov.cell(row=_header_at, column=col, value=text)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = _fill(NAVY)
        c.alignment = Alignment(vertical="center", indent=1)
    r = _header_at + 1
    for path, cat, inside in groups:
        c = ov.cell(row=r, column=2, value=("    " * path.count("/")) + (_clean(cat.get("name")) or path))
        _link(c, f"'Glossary'!A{cat_row[path]}")
        ov.cell(row=r, column=3, value=len(inside)).alignment = Alignment(horizontal="center", vertical="top")
        d = ov.cell(row=r, column=4, value=_clean(cat.get("description")))
        d.alignment = WRAP
        d.font = Font(size=10, color=MUTED)
        for col in (2, 3, 4):
            ov.cell(row=r, column=col).border = Border(bottom=THIN)
        ov.row_dimensions[r].height = _height([(d.value or "", 70)], 13.5)
        r += 1

    r += 1
    ov.cell(row=r, column=2, value="Status").font = Font(bold=True, color=NAVY)
    r += 1
    for status in ("approved", "review", "draft", "deprecated"):
        if counts.get(status):
            ov.cell(row=r, column=2, value=status).fill = _fill(STATUS_FILL[status])
            ov.cell(row=r, column=3, value=counts[status]).alignment = Alignment(horizontal="center")
            r += 1
    r += 1
    ov.cell(row=r, column=2, value="Sheets").font = Font(bold=True, color=NAVY)
    for sheet, what in (("Glossary", "terms grouped by category, ready to read or print"),
                        ("Terms", "one row per term with every main field; use the filters"),
                        ("Relations", "links between terms; click a term to jump to it"),
                        ("References", "sources cited by each term, with DOI or URL links")):
        r += 1
        c = ov.cell(row=r, column=2, value=sheet)
        _link(c, f"'{sheet}'!A1")
        ov.cell(row=r, column=4, value=what).font = Font(color=MUTED)
    _page(ov, landscape=False)

    # ---- Terms (flat, filterable) ----------------------------------------------------------------
    ts = wb.create_sheet("Terms")
    cols = ["ID", "Term", "Abbreviation", "Symbol", "Category", "Status", "Definition", "Description",
            "Notes", "Pitfalls", "Formula", "Units", "Synonyms", "Tags", "Authors", "Reviewers", "Updated"]
    widths = [26, 30, 12, 10, 26, 11, 60, 60, 40, 40, 26, 20, 30, 20, 22, 22, 12]
    _widths(ts, widths)
    _header(ts, 1, cols)
    ts.freeze_panes = "C2"
    r = 2
    for path, cat, inside in groups:
        for t in inside:
            values = [t["id"], t["term"], t.get("abbreviation"), t.get("symbol"), _clean(cat.get("name")) or path,
                      t.get("status"), _clean(t.get("definition")), _clean(t.get("description")),
                      "\n".join(_clean(x) for x in t.get("notes") or []),
                      "\n".join(_clean(x) for x in t.get("pitfalls") or []), t.get("formula"), _units(t),
                      _synonyms(t), ", ".join(t.get("tags") or []), ", ".join(t.get("authors") or []),
                      ", ".join(t.get("reviewers") or []), str(t.get("updated") or "")]
            for col, v in enumerate(values, 1):
                c = ts.cell(row=r, column=col, value=v if v not in ("", None) else None)
                c.alignment = WRAP
            _link(ts.cell(row=r, column=2), loc(t["id"]))
            if t.get("status") in STATUS_FILL:
                ts.cell(row=r, column=6).fill = _fill(STATUS_FILL[t["status"]])
            ts.row_dimensions[r].height = min(120, _height([(str(v or ""), w) for v, w in zip(values, widths)]))
            r += 1
    if r > 2:
        _table(ts, f"A1:{get_column_letter(len(cols))}{r - 1}", "Terms")
    _page(ts, title_rows="1:1")

    # ---- Relations -------------------------------------------------------------------------------
    rs = wb.create_sheet("Relations")
    _widths(rs, [34, 16, 34, 50])
    _header(rs, 1, ["Term", "Relation", "Related term", "Note"])
    rs.freeze_panes = "A2"
    r = 2
    for path, cat, inside in groups:
        for t in inside:
            for rel in t.get("related_terms") or []:
                if rel.get("id") not in terms:
                    continue
                a = rs.cell(row=r, column=1, value=t["term"])
                _link(a, loc(t["id"]))
                rs.cell(row=r, column=2, value=rel.get("relation", "related-to"))
                b = rs.cell(row=r, column=3, value=terms[rel["id"]]["term"])
                _link(b, loc(rel["id"]))
                rs.cell(row=r, column=4, value=_clean(rel.get("note")) or None).alignment = WRAP
                r += 1
    if r > 2:
        _table(rs, f"A1:D{r - 1}", "Relations")
    _page(rs, landscape=False, title_rows="1:1")

    # ---- References ------------------------------------------------------------------------------
    fs = wb.create_sheet("References")
    _widths(fs, [30, 12, 90, 40, 14])
    _header(fs, 1, ["Term", "Type", "Citation", "DOI / URL", "Pages"])
    fs.freeze_panes = "A2"
    r = 2
    for path, cat, inside in groups:
        for t in inside:
            for ref in t.get("references") or []:
                if not isinstance(ref, dict):
                    ref = {"citation": ref}
                a = fs.cell(row=r, column=1, value=t["term"])
                _link(a, loc(t["id"]))
                fs.cell(row=r, column=2, value=ref.get("type") or None)
                cit = _clean(ref.get("citation"))
                fs.cell(row=r, column=3, value=cit or None).alignment = WRAP
                href = f"https://doi.org/{ref['doi']}" if ref.get("doi") else (ref.get("url") or "")
                if href:
                    c = fs.cell(row=r, column=4, value=ref.get("doi") or href)
                    c.hyperlink = href
                    c.font = Font(color=BLUE, underline="single")
                    c.alignment = WRAP
                fs.cell(row=r, column=5, value=_clean(ref.get("pages")) or None)
                fs.row_dimensions[r].height = _height([(cit, 90)])
                r += 1
    if r > 2:
        _table(fs, f"A1:E{r - 1}", "References")
    _page(fs, title_rows="1:1")

    wb.active = 0
    wb.properties.title = TITLE
    wb.properties.subject = SUBTITLE
    wb.properties.creator = "Amphos 21"
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    return out
