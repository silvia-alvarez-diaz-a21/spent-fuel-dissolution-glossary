from openpyxl import load_workbook

from glossary_tools.__main__ import main
from glossary_tools.core import GLOSSARY, validate
from glossary_tools.excel import build_excel

from test_glossary import EXAMPLE, gl, write  # noqa: F401  (gl is a fixture)


def test_real_glossary_workbook_links_resolve(tmp_path):
    g = validate(GLOSSARY, None)
    out = build_excel(g, tmp_path / "g.xlsx")
    wb = load_workbook(out)
    assert wb.sheetnames == ["Overview", "Glossary", "Terms", "Relations", "References"]
    glossary = wb["Glossary"]
    terms = {glossary.cell(row=r, column=1).value for r in range(1, glossary.max_row + 1)}
    assert wb["Terms"].max_row == len(g.terms) + 1
    for ws in wb:
        for row in ws.iter_rows():
            for c in row:
                if c.hyperlink is not None and c.hyperlink.location:
                    sheet, cell = c.hyperlink.location.rsplit("!", 1)
                    target = wb[sheet.strip("'")][cell]
                    assert target.value, f"{ws.title}!{c.coordinate} links to an empty cell"
    assert any(v and v.startswith("Fraction of Inventory") for v in terms) or len(terms) > 1


def test_cli_excel(gl, tmp_path):  # noqa: F811
    write(gl, EXAMPLE)
    out = tmp_path / "g.xlsx"
    assert main(["--glossary", str(gl), "excel", "--out", str(out)]) == 0
    wb = load_workbook(out)
    assert wb["Terms"]["B2"].value == EXAMPLE["term"]
    assert main(["--glossary", str(gl), "excel", "--approved-only", "--out", str(tmp_path / "a.xlsx")]) == 0


def test_excel_refuses_invalid_glossary(gl, tmp_path):  # noqa: F811
    write(gl, {**EXAMPLE, "status": "approved"})
    assert main(["--glossary", str(gl), "excel", "--out", str(tmp_path / "g.xlsx")]) == 1
    assert not (tmp_path / "g.xlsx").exists()
