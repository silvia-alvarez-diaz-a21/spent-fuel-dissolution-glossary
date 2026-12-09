# 

# Spent Fuel Dissolution Glossary

## 1. Project purpose

The **Spent Fuel Dissolution Glossary** is a controlled vocabulary developed to support the spent nuclear fuel leaching and dissolution database ([snf-db-app](https://claude.ai/spent_nuclear_fuel_db/snf-db-app)). Its purpose is to establish a consistent and structured definition of the scientific concepts, parameters, and terminology used to describe spent nuclear fuel dissolution experiments.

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

How to write and review terms: [docs/WRITING_GUIDE.md](https://claude.ai/chat/docs/WRITING_GUIDE.md).
Candidate terms not written yet, with working notes and sources: [docs/TERM_BACKLOG.md](https://claude.ai/chat/docs/TERM_BACKLOG.md).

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
├── docs/                                 Project documentation and guidelines
│   ├── README.md                         Project overview and repository documentation
│   ├── TERM_BACKLOG.md                   Candidate terms from the original Glossary.xlsx
│   └── WRITING_GUIDE.md                  Guidance for writing and reviewing glossary terms
│
├── glossary/                             Main glossary, organized into scientific categories
│   ├── deep-geological-repository/
│   ├── experimental-techniques/
│   ├── fuel-microstructure-and-phases/
│   ├── irradiated-fuel/
│   ├── nuclear-fuel/
│   ├── quantities-and-units/
│   └── sf-dissolution/
│       ├── _category.yaml                Category name, description and metadata
│       ├── term-id-1.yaml                Individual glossary term
│       ├── term-id-2.yaml                Individual glossary term
│       └── term-id-3.yaml                Individual glossary term
│
├── glossary_tools/                       Python tools for managing and processing the glossary
│   ├── __init__.py                       Package initialization
│   ├── __main__.py                       Command-line interface
│   ├── core.py                           Core functions for loading, validating and building the glossary
│   ├── glossary_table.py                 Glossary table generation
│   ├── pdf.py                            PDF export functionality
│   └── word.py                           Word document export functionality
│
├── schema/                               JSON Schemas defining the structure of glossary data
│   ├── category.schema.json              Validation rules for category descriptions
│   └── term.schema.json                  Validation rules for individual glossary terms
│
├── templates/                            Templates for creating new glossary entries
│   ├── _category.yaml                    Blank category template
│   ├── term.example.yaml                 Completed example (FIAP)
│   └── term.yaml                         Blank term template with field explanations
│
├── tests/                                Automated tests for the glossary tools
│   └── test_glossary.py                  Tests for glossary functionality
│
├── .flake8                               Python code style configuration
├── .gitignore                            Files and directories excluded from Git
├── .gitlab-ci.yml                        GitLab continuous integration configuration
└── requirements.txt                      Required Python packages and dependencies
```

Each category folder contains a `_category.yaml` file describing the category and individual YAML files representing its glossary terms. Each term file is named after its unique identifier (`id/`) and follows the structure defined in `templates/term.yaml`.

The repository therefore separates glossary content, templates, validation rules, development tools, tests, and documentation. This separation makes the glossary easier to maintain and extend while keeping its scientific content independent of the tools used to process and publish it.

## 5. What a term contains

Each glossary entry follows the standardized structure defined in `templates/term.yaml`. The template is divided into six sections:


| Section                            | Fields                                                                                  | Purpose                                                                                            |
| ------------------------------------ | ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| **1. Basic information**           | `id`,`term`,`abbreviation`,`symbol`,`category`,`tags`,`status`                          | Identification, classification, search and review workflow                                         |
| **2. Scientific content**          | `definition`,`description`,`notes`,`pitfalls`                                           | Scientific definition, extended explanation and practical information                              |
| **3. Related terms**               | `related_terms`(`id`,`relation`, optional`note`)                                        | Establishing relationships between concepts and supporting navigation and thesaurus exports (SKOS) |
| **4. Formula and units**           | `formula`,`formula_variables`,`units`(`si`,`db`,`other`)                                | Documenting mathematical expressions, their variables and associated units                         |
| **5. References and contributors** | `references`(`type`,`citation`,`url`,`pages`),`authors`,`reviewers`,`created`,`updated` | Scientific traceability, attribution and review history                                            |
| **6. Other names (optional)**      | `synonyms`,`translations`                                                               | Recording alternative names and translations to support terminology search and matching            |

Optional fields can be left empty or omitted when they are not applicable. Each term should have a unique identifier `id` matching its YAML filename. An empty `authors` list is reported as a warning.

## 6. Commands (needs to be refined about validation and building comands)

```
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
# ALL THIS COMMANDS NEED TO BE CHECKED FIRST 
                                                                            #comand thar runs the table 
.venv\Scripts\python -m glossary_tools new sf-dissolution leachant          # new term from the template
.venv\Scripts\python -m glossary_tools validate                             # check everything
.venv\Scripts\python -m glossary_tools build                                # compile to dist/
.\glossary_tools\.venv\Scripts\python.exe glossary_tools\pdf.py --out docs\glossary.pdf                                 # dist/glossary.pdf (--approved-only)
.\glossary_tools\.venv\Scripts\python.exe glossary_tools\glossary_table.py                                              # glossary in excel format
.venv\Scripts\python -m glossary_tools word                                 # dist/glossary.docx (--approved-only)
.venv\Scripts\python -m pytest                                              # tests of the tools
```

`validate` checks each file against the JSON Schema, and also: **(JSON files need to be refined)**

* `id` equals the file name, `category` equals the folder;
* ids are unique, and every folder has a `_category.yaml`;
* related terms point to existing terms (a warning while those terms are not written yet), and
  broader/narrower and part-of/has-part pairs are listed on both sides (warning);
* references used in `typical_range` and `examples` exist in the term;
* approved and deprecated terms follow their rules, and dates and ranges are coherent;
* labels and synonyms shared by two terms are reported;
* every `db_mapping` table and field exists in the SNF database. This reads
  `../spent_nuclear_fuel_db/snf-db-app/backend/schema_v2.json` when it is next to this repository; another
  path can be given with `--db-schema`, and an empty value skips the check.

## 7. Using it from an API

****Application Programming Interface . Needs to be refiend maybe inlcude more relevant information about SF DataBase and figure out a way to "send" it online.** * * 

uild`writes`dist/` (not versioned), which can be served as static files or loaded by a web service:


| File                   | Content                                                  | Typical endpoint                                          |
| ------------------------ | ---------------------------------------------------------- | ----------------------------------------------------------- |
| `glossary.json`        | all terms + category tree                                | `GET /glossary`                                           |
| `categories.json`      | category tree with the ids of its terms                  | `GET /categories`                                         |
| `terms/<id>.json`      | one term                                                 | `GET /terms/{id}`                                         |
| `index_labels.json`    | lower-case label, abbreviation or synonym → term ids    | `GET /lookup?label=fiap`                                  |
| `index_db_fields.json` | `table.field`→ term ids                                 | `GET /db-fields/{table}.{field}`(help text in snf-db-app) |
| `glossary.skos.jsonld` | the glossary as a SKOS thesaurus (W3C standard, JSON-LD) | linked data, import in vocabulary tools                   |

The term `id` is the stable key: it never changes once a term is approved (deprecate it and use
`replaced_by` instead). `schema/term.schema.json` can be used as the response model of the API.
