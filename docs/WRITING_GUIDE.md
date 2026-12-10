# Writing guide

The glossary explains, term by term, the concepts of spent fuel leaching and dissolution experiments that
appear in the SNF database (`snf-db-app`) in addition to any other term that might be ralted with the same topic. Each term is a YAML file and each folder is a category, inside glossary.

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

- **References:** Support definitions and factual claims with sources. Set each reference's `type` to the
  closest match below, and provide a full citation (authors, year, title, journal or publisher, volume,
  pages) plus a URL and relevant pages, sections, or tables when available.

  | Reference type      | Use for                                                             |
  | ------------------- | ------------------------------------------------------------------- |
  | `article`         | Journal articles and other research papers.                         |
  | `report`          | Technical reports, project deliverables, and institutional reports. |
  | `book`            | Books and textbooks.                                                |
  | `standard`        | Formal standards and technical specifications.                      |
  | `thesis`          | Academic theses and dissertations.                                  |
  | `website`         | Authoritative webpages that do not fit another type.                |
  | `database`        | Scientific or technical databases.                                  |
  | `glossary`        | Other glossaries and terminology sources.                           |
  | `training-course` | Course notes and training materials.                                |
  | `other`           | A source type not covered above.                                    |
- **Synonyms:** only other names of the same concept. Similar but different concepts go in `related_terms`.
- **Related terms:** each item is `{id, relation}`, and `id` must identify another term, not a category.
  Choose the most specific applicable relation:

  | Relation                     | Use when                                                                                                                     |
  | ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
  | `related-to`               | The concepts are connected, but no more specific relation fits.                                                              |
  | `see-also`                 | A useful cross-reference for readers, without a direct semantic relationship.                                                |
  | `broader` / `narrower`   | One concept is more general (`broader`) or more specific (`narrower`) than the other.                                    |
  | `part-of` / `has-part`   | One concept is a component of (`part-of`) or contains (`has-part`) another; for example, a pellet is part of a fuel rod. |
  | `depends-on`               | A concept or process requires another concept or condition.                                                                  |
  | `influences`               | One concept or process affects another.                                                                                      |
  | `input-of` / `result-of` | A concept is used as an input to, or produced as a result of, a process.                                                     |
  | `measured-by`              | A quantity or phenomenon is measured using a method or instrument.                                                           |
  | `applied-to`               | A method or process is used on a material, object, or system.                                                                |
  | `precedes` / `follows`   | Concepts or processes occur in a defined sequence.                                                                           |
  | `opposite-of`              | The concepts describe opposing states or processes.                                                                          |

  Use the relation names exactly as listed in the term schema. For reciprocal pairs (`broader`/`narrower`
  and `part-of`/`has-part`), add the corresponding relation to the other term when appropriate.
- **Definition:** one or two self-contained sentences, with no citations inside. Everything else goes in
  `description`.
- **Do not guess:** if a value is unknown (typical range, unit, DOI…), leave the field empty. Empty is better
  than doubtful.
- **Units:** in `units`, the SI unit (`si`), the unit as stored in the database (`db`) and, in `other`, the
  ones found in papers (optionally with their conversion: `{unit: "1 (fraction)", to_db_unit: "x * 100"}`).
- **Synonyms:** only other names of the same concept. Similar but different concepts go in `related_terms`.
- **Language:** terms, definitions and descriptions are written in English. Labels in other languages go in
  `translations` (e.g. `es:`, `fr:`).

## 3. Status and review

| Status         | When                                                                                 |
| -------------- | ------------------------------------------------------------------------------------ |
| `draft`      | being written                                                                        |
| `review`     | finished, waiting for review                                                         |
| `approved`   | reviewed: needs at least one reviewer in `reviewers` and one reference or standard |
| `deprecated` | no longer used: give the term that replaces it in `replaced_by`                    |

## 4. View and share the glossary

Use the PDF export tool for a formatted document to read or share, or the Excel table tool to browse glossary terms grouped by category. See section 6 of `docs/README.md` for how to run these tools.

## 5. Check and commit changes

If the repository has a shared remote, first get the latest changes before editing:

```powershell
git pull --rebase
```

After adding or editing term files, run the structural checker from the repository root:

```powershell
.\glossary_tools\.venv\Scripts\python.exe .\glossary_tools\check_terms.py
```

The checker reports YAML syntax or schema problems by file and field. Fix the reported issues, then run it again. Repeat until it reports that all term and category files are valid. This checks structure and formatting, not scientific accuracy; review the content and sources as well.

When the check is clean, stage the files you changed and commit them:

```powershell
git add glossary/sf-dissolution/fiap.yaml
git commit -m "glossary: add fiap"
```

Replace the example path and commit message with the files and term ID for your change. If you are using a remote repository, publish the commit with:

```powershell
git push
```
