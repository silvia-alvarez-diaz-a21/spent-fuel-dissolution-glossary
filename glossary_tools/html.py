"""Render the glossary as one self-contained HTML file: a tree of linked entries, one page per term.

No dependencies: the terms are embedded as JSON and a small inline script shows one entry at a time
(``#/term/<id>``), so the file can be e-mailed or opened from disk and the browser Back button works.
Each entry shows its outgoing relations as an expandable tree (relations of relations...), the terms that
point to it, and the category tree on the side. Every link jumps to the page of that entry.
"""

from __future__ import annotations

import json
from datetime import date
from html import escape
from pathlib import Path

from .core import Glossary, _tree

TITLE = "Spent Fuel Dissolution Glossary"
SUBTITLE = "EURAD-2 SAREC (WP8) · Amphos 21"

# relation -> how the inverse reads when it is shown on the target term ("is ... of")
INCOMING = {
    "broader": "narrower", "narrower": "broader", "part-of": "has-part", "has-part": "part-of",
    "precedes": "follows", "follows": "precedes", "depends-on": "required by", "input-of": "has input",
    "result-of": "produces", "measured-by": "measures", "influences": "influenced by", "applied-to": "uses",
}

FIELDS = ("id", "term", "abbreviation", "symbol", "category", "tags", "status", "replaced_by", "definition",
          "description", "notes", "pitfalls", "related_terms", "formula", "formula_variables", "units",
          "typical_range", "references", "standards", "synonyms", "translations", "db_mapping",
          "allowed_values", "authors", "reviewers", "created", "updated")


def html_data(g: Glossary, include_drafts: bool = True) -> dict:
    """The data embedded in the page: kept terms (only the shown fields), category tree, backlinks."""
    keep = {tid for tid, t in g.terms.items() if include_drafts or t.get("status") == "approved"}
    terms = {}
    for tid in sorted(keep):
        t = {k: v for k, v in g.terms[tid].items() if k in FIELDS and v not in (None, "", [], {})}
        t["related_terms"] = [r for r in t.get("related_terms") or [] if r.get("id") in keep and r.get("id") != tid]
        terms[tid] = t
    incoming: dict[str, list[dict]] = {tid: [] for tid in terms}
    for tid, t in terms.items():
        for r in t["related_terms"]:
            rel = r.get("relation", "related-to")
            incoming[r["id"]].append({"id": tid, "relation": INCOMING.get(rel, rel)})

    def prune(nodes: list[dict]) -> list[dict]:
        out = []
        for n in nodes:
            node = {"path": n["path"], "name": n.get("name", n["id"]), "description": n.get("description", ""),
                    "terms": [x for x in n["terms"] if x in keep], "children": prune(n["children"])}
            out.append(node)
        return out

    return {"title": TITLE, "subtitle": SUBTITLE, "generated": date.today().isoformat(),
            "categories": prune(_tree(g)), "terms": terms, "incoming": incoming}


def _json_for_script(data: dict) -> str:
    """JSON safe inside <script>: no '</script>' or '<!--' can close or confuse the element."""
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def render_html(g: Glossary, include_drafts: bool = True) -> str:
    data = html_data(g, include_drafts)
    page = (Path(__file__).with_name("page.html")).read_text(encoding="utf-8")
    return (page.replace("__TITLE__", escape(TITLE))
                .replace("__DATA__", _json_for_script(data)))


def build_html(g: Glossary, out: Path, include_drafts: bool = True) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_html(g, include_drafts), encoding="utf-8", newline="\n")
    return out
