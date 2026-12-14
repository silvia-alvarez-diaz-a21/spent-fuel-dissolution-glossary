# Spent Fuel Dissolution Glossary

**[Browse the public glossary](https://silvia-alvarez-diaz-a21.github.io/spent-fuel-dissolution-glossary/)**

The website link will become active after the Pages workflow is merged to `main` and GitHub Pages is enabled.

## 1. Project purpose

The **Spent Fuel Dissolution Glossary** is a controlled vocabulary developed to support the spent nuclear fuel leaching and dissolution database (snf-db-app). Its purpose is to establish a consistent and structured definition of the scientific concepts, parameters, and terminology used to describe spent nuclear fuel dissolution experiments.

The glossary provides standardized definitions of the terms used throughout the database, including their abbreviations, synonyms, units, relevant equations, typical values, and supporting references. It also documents how individual concepts relate to experimental measurements and how they are represented and stored within the database.

By providing a common terminology and consistent descriptions, the glossary aims to improve data interpretation, consistency, traceability, and interoperability across experimental datasets originating from different sources and research activities. It serves as a reference for both database users and developers, helping ensure that experimental information is described and interpreted consistently.

This glossary is part of the work of **SAREC** ( *Release of safety relevant radionuclides from spent nuclear
fuel under deep disposal conditions* ), work package 8 of  **EURAD-2** , the European Partnership on Radioactive
Waste Management. SAREC aims at a better quantification and mechanistic understanding of the release of
safety-relevant radionuclides from spent fuel, building on the earlier EU projects FIRST-Nuclides and DisCo,
to support post-closure safety assessments of deep geological repositories. The SNF database that the
glossary describes is the SAREC WP8 database (Excel template `SAREC_WP8_DataBase_SF-D`).

Created and maintained by **[Amphos 21](https://amphos21.com/)** as a partner of EURAD-2 SAREC.

* EURAD-2 SAREC: https://www.ejp-eurad.eu/publications/eurad-2-d81-sarec-initial-sota (D8.1, initial
  state-of-the-art report) and https://igdtp.eu/activity/sarec/

## 2. Content

How to write and review terms: [docs/WRITING_GUIDE.md](docs/WRITING_GUIDE.md).
Candidate terms not written yet, with working notes and sources: [docs/TERM_BACKLOG.md](docs/TERM_BACKLOG.md).

Glossary organization and repository structure

The glossary follows a hierarchical structure designed to facilitate the organization, maintenance, validation, and retrieval of terminology. It is organized into categories and individual term entries, with standardized YAML files defining the content and JSON Schemas ensuring structural consistency.

## 3. Glossary organization

* **One file = one term:** Each term is stored in an individual YAML file following the structure `glossary/category/id.yaml`.
* **One folder = one category:** Each category has its own directory under `glossary/`, documented by an `_category.yaml` file.
* **Standardized YAML format:** Term entries follow a common structure defined by a JSON Schema, ensuring consistency across the glossary.
* **Validation and compilation:** YAML entries are validated against their respective JSON Schemas and compiled into JSON, allowing the resulting glossary data to be served through an API without additional structural transformations.

Each category is described by an `_category.yaml` file containing its `id` (matching the folder name), `name`, `description`, `order`, `translations`, and `source` (references supporting the category description). The `order` field determines the category listing order.

The current glossary includes the following categories:

* `deep-geological-repository`
* `experimental-techniques`
* `fuel-microstructure-and-phases`
* `irradiated-fuel`
* `nuclear-fuel`
* `quantities-and-units`
* `sf-dissolution`

## 4. Repository layout

The repository is organized into the following directories and files:

```
spent-fuel-dissolution-glossary/
│
├── docs/                                  Project documentation and source workbook
│   ├── Glossary_merged.xlsx               Merged source glossary workbook
│   ├── TERM_BACKLOG.md                    Candidate terms and working notes
│   └── WRITING_GUIDE.md                   Guidance for writing and reviewing terms
│
├── glossary/                              Term and category YAML files
│   ├── deep-geological-repository/
│   ├── experimental-techniques/
│   ├── fuel-microstructure-and-phases/
│   ├── irradiated-fuel/
│   ├── nuclear-fuel/
│   ├── quantities-and-units/
│   └── sf-dissolution/
│       ├── _category.yaml                 Category metadata
│       └── term-id.yaml                   Individual glossary terms
│
├── glossary_tools/                        Python tools for checking and exporting the glossary
│   ├── __main__.py                        Command line: validate, build, pdf, word, excel, html, new
│   ├── core.py                            Load, validate and compile the glossary (JSON, SKOS)
│   ├── check_terms.py                     Quick standalone check of YAML syntax and schema
│   ├── pdf.py                             Export the glossary as a PDF
│   ├── word.py                            Export the glossary as a Word document
│   ├── excel.py                           Export the glossary as an Excel workbook
│   ├── html.py, page.html                 Export the glossary as one linked HTML file
│
├── tests/                                 pytest suite of the tools
│
├── schema/                                JSON Schemas for categories and terms
│   ├── category.schema.json
│   └── term.schema.json
│
├── README.md                              Project overview (this file)
│
├── templates/                             Templates for new glossary entries
│   ├── _category.yaml
│   ├── term.example.yaml
│   └── term.yaml
│
└── website/                               Source files for the static glossary website
    ├── app.js
    ├── build_site.py
    ├── index.template.html
    └── site.css
```

This diagram lists the project folders and files shown in the VS Code Explorer. Configuration items hidden by the workspace include `.flake8`, `.gitignore`, `.gitlab-ci.yml`, `requirements.txt`, `.vscode/`, and `.github/`. The local `.git/` repository data, `.venv/` virtual environment, and Git-ignored `dist/` output are also omitted.

To find a hidden item, press **Ctrl+P** and enter its path (for example, `.vscode/settings.json` or `.venv/Scripts/python.exe`), or run `Get-ChildItem -Force` in PowerShell. To show workspace-hidden items in the Explorer, change `files.exclude` in `.vscode/settings.json`; Git-ignored folders can be shown by setting `explorer.excludeGitIgnore` to `false`.

Each category folder contains a `_category.yaml` file describing the category and individual YAML files representing its glossary terms. Each term file is named after its unique identifier (`id/`) and follows the structure defined in `templates/term.yaml`.

The repository therefore separates glossary content, templates, validation rules, Python tools, and documentation. This separation keeps the scientific content independent of the tools used to check and export it.

## 5. What a term contains

Each glossary entry follows the standardized structure defined in `templates/term.yaml`. The template is divided into seven sections:

| Section                                  | Main fields                                                                                                                | Purpose                                                                         |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| **1. Basic information**           | `id`, `term`, `abbreviation`, `symbol`, `category`, `tags`, `status`                                         | Identify and classify the term; support search and review.                      |
| **2. Scientific content**          | `definition`, `description`, `notes`, `pitfalls`                                                                   | State the meaning and provide context, practical notes, and cautions.           |
| **3. Related terms**               | `related_terms` (`id`, `relation`, optional `note`)                                                                | Link concepts and support navigation between terms.                             |
| **4. Formula and units**           | `formula`; `formula_variables` (`symbol`, `meaning`, optional `unit`); `units` (`si`, `db`, `other`)     | Record equations, define their variables, and specify units.                    |
| **5. References and contributors** | `references` (`type`, `citation`, optional `url`, `pages`); `authors`, `reviewers`, `created`, `updated` | Provide sources, attribution, and review dates.                                 |
| **6. Other names**                 | `synonyms` (`label`, `type`, optional `lang`, `note`); `translations`                                          | Record alternative labels and translations for search and use across languages. |
| **7. Link to the SNF database**    | `db_mapping` (`table`, `field`, `excel_header`, `note`); `allowed_values`                                       | Link each database column of snf-db-app to its definition and back.             |

The required fields are `id`, `term`, `category`, and `definition`. Other fields may be empty or omitted when they are not applicable. Each term's `id` should match its YAML filename.

## 6. Running the tools

Run commands from the repository root in PowerShell.

### 6.1 One-time setup

Create the virtual environment once; repeat the install when `requirements.txt` changes.

```powershell
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

### 6.2 Commands

```powershell
.venv\Scripts\python -m glossary_tools new sf-dissolution leachant   # new term from the template
.venv\Scripts\python -m glossary_tools validate                      # check everything
.venv\Scripts\python -m glossary_tools build                         # compile to dist/ (JSON for APIs, SKOS)
.venv\Scripts\python -m glossary_tools pdf                           # dist/glossary.pdf
.venv\Scripts\python -m glossary_tools word                          # dist/glossary.docx
.venv\Scripts\python -m glossary_tools excel                         # dist/glossary.xlsx
.venv\Scripts\python -m glossary_tools html                          # dist/glossary.html
.venv\Scripts\python -m pytest                                       # tests of the tools
```

Every export accepts `--out <file>` and `--approved-only` (leaves out draft, review and deprecated terms), and
refuses to run while `validate` reports errors. `dist/` is not versioned.

- **Excel**: an *Overview* sheet (counts and categories, each linking to its block), a *Glossary* sheet with the
  terms grouped by category (term, definition, related terms, units, sources; ready to print), a filterable
  *Terms* table with every main field, a *Relations* sheet where both terms link to their entry, and a
  *References* sheet with clickable DOI or URL.
- **HTML**: one self-contained file (no external scripts, styles or fonts) that can be e-mailed or opened from
  disk: one page per term (`#/term/<id>`), its related terms as an expandable tree, the terms that point to it
  ("Referenced by"), the category tree and a search box. Every link jumps to that entry and Back returns.
- **PDF**: cover, contents by category and one entry per term. `glossary_tools/pdf.py` can also run on its own
  (`python glossary_tools/pdf.py [glossary folder] [--out file.pdf]`); without `--out` it opens the PDF from
  the temporary folder.

`validate` checks each file against the JSON Schema, and also:

- `id` equals the file name, `category` equals the folder;
- ids are unique, and every folder has a `_category.yaml`;
- related terms point to existing terms (a warning while those terms are not written yet), and
  broader/narrower and part-of/has-part pairs are listed on both sides (warning);
- references used in `typical_range` and `examples` exist in the term;
- approved and deprecated terms follow their rules, and dates and ranges are coherent;
- labels and synonyms shared by two terms are reported;
- every `db_mapping` table and field exists in the SNF database. This reads
  `../spent_nuclear_fuel_db/snf-db-app/backend/schema_v2.json` when it is next to this repository; another
  path can be given with `--db-schema`, and an empty value skips the check.

`python glossary_tools/check_terms.py` is a quicker check of YAML syntax (including duplicate keys) and schema
only.

### 6.3 Using it from an API

`build` writes `dist/`, which can be served as static files or loaded by a web service:

| File | Content | Typical endpoint |
|---|---|---|
| `glossary.json` | all terms + category tree | `GET /glossary` |
| `categories.json` | category tree with the ids of its terms | `GET /categories` |
| `terms/<id>.json` | one term | `GET /terms/{id}` |
| `index_labels.json` | lower-case label, abbreviation or synonym → term ids | `GET /lookup?label=fiap` |
| `index_db_fields.json` | `table.field` → term ids | `GET /db-fields/{table}.{field}` |
| `glossary.skos.jsonld` | the glossary as a SKOS thesaurus (W3C standard, JSON-LD) | linked data |

The term `id` is the stable key: it never changes once a term is approved (deprecate it and use
`replaced_by` instead).

## 7. Public glossary website

The searchable website lets readers browse categories and search glossary terms, synonyms, abbreviations, and descriptions. It is generated as a single self-contained HTML page; repository documentation and source files are not part of the published site.

To preview it locally in VS Code:

1. Install the recommended Microsoft **Live Preview** extension if VS Code prompts you.
2. Build the page from the repository root:

```powershell
.venv\Scripts\python website\build_site.py --out dist\site
```

3. Open `dist/site/index.html` in VS Code and click **Show Preview** in the editor title bar. The preview is local to your computer.

### 7.1 Publish online

The GitHub Actions workflow in `.github/workflows/pages.yml` builds and publishes `dist/site` when changes reach `main`. To enable publishing, merge the workflow to `main`, then select **Settings > Pages > Build and deployment > GitHub Actions**. The resulting site URL is `https://silvia-alvarez-diaz-a21.github.io/spent-fuel-dissolution-glossary/`.

The repository can remain private only if its GitHub plan and organization settings allow public GitHub Pages from a private repository. Otherwise, the source repository must be public or the generated site must be published from a separate public repository.

## 8. Feedback and corrections

Readers with access to the repository's GitHub Issues can use these forms to suggest changes. Please include the term ID and supporting references when relevant:

* [Suggest a term or correct an existing entry](https://github.com/silvia-alvarez-diaz-a21/spent-fuel-dissolution-glossary/issues/new?template=term-feedback.yml)
* [Report a scientific or terminology concern](https://github.com/silvia-alvarez-diaz-a21/spent-fuel-dissolution-glossary/issues/new?template=scientific-concern.yml)
* [Suggest a general improvement](https://github.com/silvia-alvarez-diaz-a21/spent-fuel-dissolution-glossary/issues/new?template=general-suggestion.yml)

Submissions are reviewed by the glossary maintainers before changes are made. These forms require GitHub Issues to be enabled and accessible to the reader.
