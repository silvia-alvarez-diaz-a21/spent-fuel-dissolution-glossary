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

How to write and review terms: docs/WRITING_GUIDE.md.
Candidate terms not written yet, with working notes and sources: docs/TERM_BACKLOG.md.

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
├── .github/                              GitHub feedback forms for readers
│   ├── ISSUE_TEMPLATE/
│   │   ├── term-feedback.yml              Suggest a term or correct an existing entry
│   │   ├── scientific-concern.yml         Report a scientific or terminology concern
│   │   └── general-suggestion.yml         Suggest a general improvement
│   └── workflows/
│       └── pages.yml                      Build and publish the public glossary site
│
├── .vscode/                               VS Code preview recommendation and settings
│   ├── extensions.json                    Recommend Microsoft Live Preview
│   └── settings.json                      Open Live Preview inside VS Code
│
├── docs/                                 Project documentation and guidelines
│   ├── Glossary_merged.xlsx               Merged source glossary workbook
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
├── glossary_tools/                       Python tools for checking and exporting the glossary
│   ├── .venv/                            Local Python environment (ignored by Git; create once)
│   ├── check_terms.py                    Check term and category YAML syntax and structure
│   ├── glossary_table.py                 Create an Excel table grouped by category
│   └── pdf.py                            Export the glossary as a PDF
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
├── website/                               Source files for the static glossary website
│   ├── app.js                             Search, category navigation, and term details
│   ├── build_site.py                      Build the self-contained website from glossary YAML
│   ├── index.template.html                Website page template
│   └── site.css                           Website styling
│
├── .flake8                               Python code style configuration
├── .gitignore                            Files and directories excluded from Git
├── .gitlab-ci.yml                        GitLab continuous integration configuration
└── requirements.txt                      Required Python packages and dependencies
```

Each category folder contains a `_category.yaml` file describing the category and individual YAML files representing its glossary terms. Each term file is named after its unique identifier (`id/`) and follows the structure defined in `templates/term.yaml`.

The repository therefore separates glossary content, templates, validation rules, Python tools, and documentation. This separation keeps the scientific content independent of the tools used to check and export it.

## 5. What a term contains

Each glossary entry follows the standardized structure defined in `templates/term.yaml`. The template is divided into six sections:

| Section                                  | Main fields                                                                                                                | Purpose                                                                         |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| **1. Basic information**           | `id`, `term`, `abbreviation`, `symbol`, `category`, `tags`, `status`                                         | Identify and classify the term; support search and review.                      |
| **2. Scientific content**          | `definition`, `description`, `notes`, `pitfalls`                                                                   | State the meaning and provide context, practical notes, and cautions.           |
| **3. Related terms**               | `related_terms` (`id`, `relation`, optional `note`)                                                                | Link concepts and support navigation between terms.                             |
| **4. Formula and units**           | `formula`; `formula_variables` (`symbol`, `meaning`, optional `unit`); `units` (`si`, `db`, `other`)     | Record equations, define their variables, and specify units.                    |
| **5. References and contributors** | `references` (`type`, `citation`, optional `url`, `pages`); `authors`, `reviewers`, `created`, `updated` | Provide sources, attribution, and review dates.                                 |
| **6. Other names**                 | `synonyms` (`label`, `type`, optional `lang`, `note`); `translations`                                          | Record alternative labels and translations for search and use across languages. |

The required fields are `id`, `term`, `category`, and `definition`. Other fields may be empty or omitted when they are not applicable. Each term's `id` should match its YAML filename.

## 6. Running the tools

Run commands from the repository root in PowerShell. Create the virtual environment only once; if `glossary_tools\.venv` already exists, skip the first command. Install dependencies when setting up the environment, and repeat the install if `requirements.txt` changes.

```powershell
py -3 -m venv .\glossary_tools\.venv
.\glossary_tools\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The install command either installs missing packages or reports that they are already satisfied. Run each tool from the repository root:

1. Check term and category YAML syntax and structure against their schemas. On success, the checker prints the number of files checked; errors include the file and field.

   ```powershell
   .\glossary_tools\.venv\Scripts\python.exe .\glossary_tools\check_terms.py
   ```
   Example success output:

   ```text
   Checked <number> term file(s) and <number> category file(s); YAML syntax and structure are valid.
   ```
2. Create and open an Excel table of glossary terms grouped by category. The workbook is opened in the system temporary folder, not in the repository.

   ```powershell
   .\glossary_tools\.venv\Scripts\python.exe .\glossary_tools\glossary_table.py .\glossary
   ```
   Example output:

   ```text
   Terms per category:
     <category name>: <number> terms (with description)
   Total: <number> terms in <number> categories
   Opening in Excel...
   ```
3. Generate a PDF glossary inside the repository at `docs/glossary.pdf`. Any file warnings are printed below the summary.

   ```powershell
   .\glossary_tools\.venv\Scripts\python.exe .\glossary_tools\pdf.py .\glossary --out .\docs\glossary.pdf
   ```
   Example output:

   ```text
   <number> terms, <number> categories -> docs\glossary.pdf
   ```
4. To save a separate copy on your Windows Desktop, use this command. Windows resolves each user's configured Desktop path, including OneDrive-redirected Desktops.

   ```powershell
   & .\glossary_tools\.venv\Scripts\python.exe .\glossary_tools\pdf.py .\glossary --out (Join-Path ([Environment]::GetFolderPath([Environment+SpecialFolder]::Desktop)) 'glossary.pdf')
   ```
   Example output:

   ```text
   <number> terms, <number> categories -> <your Desktop>\glossary.pdf
   ```

## 7. Public glossary website

The searchable website lets readers browse categories and search glossary terms, synonyms, abbreviations, and descriptions. It is generated as a single self-contained HTML page; repository documentation and source files are not part of the published site.

To preview it locally in VS Code:

1. Install the recommended Microsoft **Live Preview** extension if VS Code prompts you.
2. Build the page from the repository root:

```powershell
& .\glossary_tools\.venv\Scripts\python.exe .\website\build_site.py --out .\dist\site
```

3. Open `dist/site/index.html` in VS Code and click **Show Preview** in the editor title bar. The preview is local to your computer.

### Publish online

The GitHub Actions workflow in `.github/workflows/pages.yml` builds and publishes `dist/site` when changes reach `main`. To enable publishing, merge the workflow to `main`, then select **Settings > Pages > Build and deployment > GitHub Actions**. The resulting site URL is `https://silvia-alvarez-diaz-a21.github.io/spent-fuel-dissolution-glossary/`.

The repository can remain private only if its GitHub plan and organization settings allow public GitHub Pages from a private repository. Otherwise, the source repository must be public or the generated site must be published from a separate public repository.

## 8. Feedback and corrections

Readers with access to the repository's GitHub Issues can use these forms to suggest changes. Please include the term ID and supporting references when relevant:

* [Suggest a term or correct an existing entry](https://github.com/silvia-alvarez-diaz-a21/spent-fuel-dissolution-glossary/issues/new?template=term-feedback.yml)
* [Report a scientific or terminology concern](https://github.com/silvia-alvarez-diaz-a21/spent-fuel-dissolution-glossary/issues/new?template=scientific-concern.yml)
* [Suggest a general improvement](https://github.com/silvia-alvarez-diaz-a21/spent-fuel-dissolution-glossary/issues/new?template=general-suggestion.yml)

Submissions are reviewed by the glossary maintainers before changes are made. These forms require GitHub Issues to be enabled and accessible to the reader.
