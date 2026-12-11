"""Build a self-contained searchable website from the glossary YAML files."""

import argparse
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / "glossary"
WEBSITE = ROOT / "website"


def load_glossary() -> tuple[list[dict], list[dict]]:
    categories = []
    terms = []
    for path in sorted(GLOSSARY.rglob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            continue
        if path.name.lower() == "_category.yaml":
            category_path = path.parent.relative_to(GLOSSARY).as_posix()
            categories.append({"path": category_path, **data})
        elif data.get("term"):
            data["category_path"] = path.parent.relative_to(GLOSSARY).as_posix()
            terms.append(data)

    category_order = {
        category["path"]: (category.get("order", 999), category.get("name", "").casefold())
        for category in categories
    }
    categories.sort(key=lambda category: category_order[category["path"]])
    terms.sort(key=lambda term: (
        category_order.get(term["category_path"], (999, "")),
        str(term.get("term", "")).casefold(),
    ))
    return categories, terms


def build_site(output: Path) -> Path:
    categories, terms = load_glossary()
    template = (WEBSITE / "index.template.html").read_text(encoding="utf-8")
    styles = (WEBSITE / "site.css").read_text(encoding="utf-8")
    app = (WEBSITE / "app.js").read_text(encoding="utf-8")
    data = json.dumps({"categories": categories, "terms": terms}, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")

    page = template.replace("__STYLES__", styles).replace("__DATA__", data).replace("__APP__", app)
    if "__STYLES__" in page or "__DATA__" in page or "__APP__" in page:
        raise ValueError("Website template contains an unresolved build placeholder")

    output.mkdir(parents=True, exist_ok=True)
    destination = output / "index.html"
    destination.write_text(page, encoding="utf-8")
    return destination


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build a searchable static glossary website.")
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / "site", help="output directory")
    args = parser.parse_args(argv)
    destination = build_site(args.out)
    categories, terms = load_glossary()
    print(f"Built site: {len(terms)} terms, {len(categories)} categories -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
