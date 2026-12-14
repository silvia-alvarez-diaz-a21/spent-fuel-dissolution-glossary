# Term backlog

Candidate terms collected by **Stefanos Koutris** in the original `first Glossary.xlsx`, within the framework of  **Amphos 21, EURAD-2 SAREC WP8** .

This file documents the candidate-term inventory used during the development of the Spent Fuel Dissolution Glossary. The original term tables have been consolidated into the Excel workbook `Glossary_merged.xlsx`, which is stored in the `docs/` directory of this repository.

## 1. Location in the repository

The Excel workbook is maintained alongside the project documentation:

```
spent-fuel-dissolution-glossary/
│
├── docs/
│   ├── README.md
│   ├── TERM_BACKLOG.md
│   ├── Glossary_merged.xlsx   <-- Complete candidate-term inventory
│   └── WRITING_GUIDE.md
```

## 2. Contents of the Excel workbook

The workbook contains approximately 690 candidate terms organized into 14 main categories and 44 subgroups. It preserves the information collected during the initial compilation, including:

* **Category and sub-group:** Original classification of each candidate term.
* **Term:** Scientific term or concept.
* **Acronym / symbol:** Abbreviations and symbols, where available.
* **Also known as / variants:** Alternative names and terminology variants.
* **Explanation:** Preliminary explanations and working definitions.
* **Source:** Available references and source information.
* **Notes / comments:** Additional remarks and observations.
* **Your original tag / colour:** Original classification markers.
* **Found in:** Existing glossary entries or related locations, where identified.
* **Status:** Current state of development of each candidate term.

## 3. How to use the backlog

The Excel workbook serves as the working inventory for selecting, organizing and tracking terms during glossary development.

Terms selected for inclusion are progressively transferred into individual YAML files under the appropriate category directory in `glossary/`. Their content is then written and maintained according to the structure defined in `templates/term.yaml` and the guidance in `docs/WRITING_GUIDE.md` and `docs/README.md`.

Terms can also be added to the excel progresively as a proceess to increase the initial inventory for the final glossary.

The original explanations and notes in the workbook should be treated as  **preliminary working material, not reviewed scientific definitions** . Some entries may be incomplete, uncertain or AI-generated. They must be checked against their original sources and scientifically reviewed before being used in an approved glossary entry.

The Excel workbook is retained as the source inventory; the YAML files represent the structured glossary entries maintained in the repository.
