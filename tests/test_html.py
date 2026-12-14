import json
import re

from glossary_tools.__main__ import main
from glossary_tools.core import GLOSSARY, validate
from glossary_tools.html import html_data, render_html

from test_glossary import EXAMPLE, gl, write  # noqa: F401  (gl is a fixture)

DATA = re.compile(r'<script type="application/json" id="glossary-data">(.*?)</script>', re.S)


def embedded(page: str) -> dict:
    m = DATA.search(page)
    assert m, "no embedded data"
    return json.loads(m.group(1))


def test_real_glossary_renders_and_every_link_resolves():
    g = validate(GLOSSARY, None)
    page = render_html(g)
    data = embedded(page)
    assert set(data["terms"]) == set(g.terms)
    for tid, t in data["terms"].items():
        for r in t["related_terms"]:
            assert r["id"] in data["terms"] and r["id"] != tid
            assert any(x["id"] == tid for x in data["incoming"][r["id"]])
    listed = []

    def walk(nodes):
        for n in nodes:
            listed.extend(n["terms"])
            walk(n["children"])
    walk(data["categories"])
    assert sorted(listed) == sorted(data["terms"])


def test_single_file_without_dependencies():
    page = render_html(validate(GLOSSARY, None))
    assert page.startswith("<!doctype html>") and page.rstrip().endswith("</html>")
    assert not re.search(r"<(script|img|iframe)[^>]*\bsrc=", page, re.I)
    assert not re.search(r"<link\b", page, re.I)
    assert "@import" not in page and "url(" not in page
    assert "fetch(" not in page and "XMLHttpRequest" not in page
    assert page.count("<script") == 2 and "__DATA__" not in page and "__TITLE__" not in page
    assert not re.search(r"[ \t]+$", page, re.M), "trailing whitespace"


def test_relations_tree_and_backlinks(gl):  # noqa: F811
    write(gl, EXAMPLE)
    other = {"id": "leaching", "term": "Leaching", "category": "sf-dissolution", "definition": "Release.",
             "authors": ["A"],
             "related_terms": [{"id": "fiap", "relation": "broader"}, {"id": "nope", "relation": "related-to"}]}
    write(gl, other)
    data = html_data(validate(gl, None))
    assert data["terms"]["leaching"]["related_terms"] == [{"id": "fiap", "relation": "broader"}]   # unknown dropped
    assert {"id": "leaching", "relation": "narrower"} in data["incoming"]["fiap"]
    assert "#/term/" in render_html(validate(gl, None))


def test_approved_only_drops_drafts_and_their_links(gl):  # noqa: F811
    write(gl, EXAMPLE)
    write(gl, {"id": "leaching", "term": "Leaching", "category": "sf-dissolution", "definition": "x",
               "status": "draft", "related_terms": [{"id": "fiap", "relation": "related-to"}]})
    g = validate(gl, None)
    approved = {t for t, v in g.terms.items() if v.get("status") == "approved"}
    data = html_data(g, include_drafts=False)
    assert set(data["terms"]) == approved and "leaching" not in data["terms"]
    assert all(r["id"] in data["terms"] for t in data["terms"].values() for r in t["related_terms"])


def test_text_cannot_break_out_of_the_script(gl):  # noqa: F811
    evil = "</script><script>alert(1)</script><!-- &  "
    write(gl, {**EXAMPLE, "definition": evil})
    page = render_html(validate(gl, None))
    assert "alert(1)</script>" not in page and "<!--" not in page.split("glossary-data")[1]
    assert embedded(page)["terms"]["fiap"]["definition"] == evil
    assert "innerHTML" not in page   # the page only writes text nodes


def test_cli_html(gl, tmp_path):  # noqa: F811
    write(gl, EXAMPLE)
    out = tmp_path / "sub" / "g.html"
    assert main(["--glossary", str(gl), "--db-schema", "", "html", "--out", str(out)]) == 0
    assert "fiap" in embedded(out.read_text(encoding="utf-8"))["terms"]
    assert main(["--glossary", str(gl), "--db-schema", "", "html", "--approved-only",
                 "--out", str(tmp_path / "a.html")]) == 0


def test_cli_html_refuses_invalid_glossary(gl, tmp_path):  # noqa: F811
    write(gl, {**EXAMPLE, "status": "approved", "reviewers": []})
    assert main(["--glossary", str(gl), "html", "--out", str(tmp_path / "g.html")]) == 1
    assert not (tmp_path / "g.html").exists()
