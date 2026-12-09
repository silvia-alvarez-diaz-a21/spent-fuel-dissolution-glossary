# Writing guide

The glossary explains, term by term, the concepts of spent fuel leaching and dissolution experiments that
appear in the SNF database (`snf-db-app`) in addition to any other term that might be ralted with the same topic. Each term is a YAML file and each folder is a category, inside glossary/

## 1. Create a term

1. **Choose the category** (folder) the term belongs to. If it doesn't exist, create a new folder, copy `templates/_category.yaml` into it, and fill in the category description and sources.
2. Check `docs/TERM_BACKLOG.md` for existing notes and references about the term.
3. **Choose an ID** : English, lowercase, short and descriptive (e.g. `fiap`, `burnup`, `instant-release-fraction`).
4. **Create the term file** :

* Create a new YAML file inside the appropriate category folder.
* Name it using the term ID (e.g. `leachant.yaml`).
* Copy the contents of `templates/term.yaml` into it.
* Fill in the fields following the template comments.

## 2. Content rules

- **Language:** terms, definitions and descriptions are written in English. Labels in other languages go in
  `translations` (e.g. `es:`, `fr:`).
- **Definition:** one or two self-contained sentences, with no citations inside. Everything else goes in
  `description`.
- **Do not guess:** if a value is unknown (typical range, unit, DOI…), leave the field empty. Empty is better
  than doubtful.
- **Every statement has a source** in `references`: full citation (authors, year, title, journal or
  publisher, volume, pages), or URL when available, and the pages or table used if available.
- **Synonyms:** only other names of the same concept. Similar but different concepts go in `related_terms`.
- **Related terms:** each item is `{id, relation}`, and `id` is the id of another term (not a category).
  Use only the relations listed in the template. `broader` is the more general concept and `narrower` the
  more specific one; `part-of` / `has-part` is for physical components (pellet part-of fuel-rod). List both
  sides: if `fiap` has `{id: release-fraction, relation: broader}`, `release-fraction` should have
  `{id: fiap, relation: narrower}`.
- **Units:** in `units`, the SI unit (`si`), the unit as stored in the database (`db`) and, in `other`, the
  ones found in papers (optionally with their conversion: `{unit: "1 (fraction)", to_db_unit: "x * 100"}`).

## 3. Status and review

| Status         | When                                                                                 |
| -------------- | ------------------------------------------------------------------------------------ |
| `draft`      | being written                                                                        |
| `review`     | finished, waiting for review                                                         |
| `approved`   | reviewed: needs at least one reviewer in `reviewers` and one reference or standard |
| `deprecated` | no longer used: give the term that replaces it in `replaced_by`                    |


## 4. View and share the glossary

To generate the glossary in **PDF** format, run the following command in the VS Code PowerShell terminal:

```
.\glossary_tools\.venv\Scripts\python.exe glossary_tools\pdf.py --out docs\glossary.pdf
```

The PDF file will be saved in the `docs/` folder. It contains the latest version of the glossary available in the repository, formatted for easy reading and sharing.

To open the glossary as an **Excel** spreadsheet on your local computer, run:

```
.\glossary_tools\.venv\Scripts\python.exe glossary_tools\glossary_table.py
```

This script extracts the glossary terms and generates the glossary table in Excel format.

## 5. Commit the changes

Before each commit, `validate` without errors and `pytest` passing:

```
.venv\Scripts\python -m glossary_tools validate
.venv\Scripts\python -m pytest
git add glossary
git commit -m "glossary: add fiap"
```
