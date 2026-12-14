"""Check glossary term YAML syntax and structure against the project schema.

Usage:
    python glossary_tools/check_terms.py
    python glossary_tools/check_terms.py --glossary path/to/glossary
    python glossary_tools/check_terms.py --category-template path/to/_category.yaml
"""

import argparse
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from yaml.constructor import ConstructorError
from yaml.nodes import MappingNode


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys."""


def construct_unique_mapping(loader, node, deep=False):
    if not isinstance(node, MappingNode):
        raise ConstructorError(None, None, "expected a mapping", node.start_mark)

    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in mapping
        except TypeError as exc:
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                "found an unhashable key",
                key_node.start_mark,
            ) from exc
        if duplicate:
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"found duplicate key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_unique_mapping
)


def load_yaml(path: Path):
    with path.open(encoding="utf-8-sig") as stream:
        return yaml.load(stream, Loader=UniqueKeyLoader)


def relative_path(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def load_validator(template_path: Path, schema_path: Path, label: str):
    try:
        template = load_yaml(template_path)
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError, ValueError) as exc:
        print(f"Could not load {label} template or schema: {exc}", file=sys.stderr)
        return None

    if not isinstance(template, dict) or not isinstance(schema, dict):
        print(f"{label.capitalize()} template and schema must be mappings/objects.", file=sys.stderr)
        return None

    try:
        Draft202012Validator.check_schema(schema)
    except Exception as exc:
        print(f"Invalid {label} schema: {exc}", file=sys.stderr)
        return None

    properties = schema.get("properties", {})
    template_only = set(template) - set(properties)
    required_missing = set(schema.get("required", [])) - set(template)
    if template_only or required_missing:
        if template_only:
            print(f"{label.capitalize()} template fields absent from schema: {sorted(template_only)}", file=sys.stderr)
        if required_missing:
            print(
                f"Schema-required {label} fields absent from template: {sorted(required_missing)}",
                file=sys.stderr,
            )
        return None

    return Draft202012Validator(schema)


def main(argv=None) -> int:
    project_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Check glossary term and category YAML syntax and structure."
    )
    parser.add_argument("--glossary", type=Path, default=project_root / "glossary")
    parser.add_argument("--template", type=Path, default=project_root / "templates" / "term.yaml")
    parser.add_argument("--schema", type=Path, default=project_root / "schema" / "term.schema.json")
    parser.add_argument(
        "--category-template", type=Path, default=project_root / "templates" / "_category.yaml"
    )
    parser.add_argument(
        "--category-schema", type=Path, default=project_root / "schema" / "category.schema.json"
    )
    args = parser.parse_args(argv)

    term_validator = load_validator(args.template, args.schema, "term")
    category_validator = load_validator(args.category_template, args.category_schema, "category")
    if term_validator is None or category_validator is None:
        return 2

    if not args.glossary.is_dir():
        print(f"Glossary directory does not exist: {args.glossary}", file=sys.stderr)
        return 2

    term_files = sorted(
        path for path in args.glossary.rglob("*")
        if path.is_file()
        and path.suffix.lower() in {".yaml", ".yml"}
        and path.name.lower() not in {"_category.yaml", "_category.yml", "category.yaml", "category.yml"}
    )
    category_files = sorted(
        path for path in args.glossary.rglob("*")
        if path.is_file() and path.name.lower() in {"_category.yaml", "_category.yml"}
    )
    errors = []

    for files, validator in (
        (term_files, term_validator),
        (category_files, category_validator),
    ):
        for path in files:
            display_path = relative_path(path, args.glossary)
            try:
                data = load_yaml(path)
            except (OSError, yaml.YAMLError) as exc:
                mark = getattr(exc, "problem_mark", None)
                location = f"line {mark.line + 1}" if mark else "YAML parse error"
                detail = getattr(exc, "problem", str(exc))
                errors.append(f"{display_path}:{location}: {detail}")
                continue

            for error in sorted(validator.iter_errors(data), key=lambda item: list(map(str, item.absolute_path))):
                location = ".".join(str(part) for part in error.absolute_path) or "<root>"
                errors.append(f"{display_path}:{location}: {error.message}")

    if errors:
        print(
            f"Found {len(errors)} issue(s) in {len(term_files)} term file(s) "
            f"and {len(category_files)} category file(s):"
        )
        for error in errors:
            print(f"  {error}")
        return 1

    print(
        f"Checked {len(term_files)} term file(s) and {len(category_files)} category file(s); "
        "YAML syntax and structure are valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
