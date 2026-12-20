# Medical Coding and Narrative Quality — Pharmacovigilance Task 2

**Track:** Pharmacovigilance (Beginner-friendly)  
**Context:** Aranya Therapeutics (fictional practice dataset by EdVyro)

## Project Overview

This repository contains the completed deliverables for **Medical Coding and Narrative Quality**, demonstrating consistent product normalization, adverse event coding against a controlled practice dictionary (stand-in for MedDRA), a chronological case narrative built strictly from supplied facts, and a completed quality-control (QC) checklist.

## Repository Structure

```text
├── README.md
├── coding_worksheet_completed.xlsx      # Product normalization (12) & event coding (30)
├── case_narrative_AR-2026-0417.docx     # Chronological case narrative for Case AR-2026-0417
├── qc_checklist_completed.xlsx          # Completed 10-point QC checklist
└── data/                                # Original supplied source files
    ├── product_dictionary.csv
    ├── reported_products.csv
    ├── practice_term_list.csv
    ├── verbatim_terms.csv
    ├── case-for-narrative.txt
    └── pv-case-intake-sample.csv
```

## Highlights & Quality Approach

- **Product Normalization (12 entries):** Normalized to trade name, active ingredient, drug class, strength, dose, frequency, and route. Flagged **P12 (`Lomarex gel`)** as an unmatched formulation since the product dictionary only contains oral tablets (200 mg, 400 mg). Missing frequencies (`P01`, `P10`) and single-option strengths (`P11`) are explicitly noted.
- **Event Coding (30 verbatims):** Mapped strictly to the most specific supported term without diagnosing beyond reporter words:
  - `V06` (*"severe stomach pain going to the back"*) → **Abdominal pain** (not *Pancreatitis*) — Low confidence with follow-up query.
  - `V09` (*"muscles aching, could not climb stairs"*) → **Myalgia** (not *Rhabdomyolysis*) — Medium confidence with follow-up query.
  - `V24` (*"swelling of lips and breathing difficulty"*) → **Hypersensitivity** (not *Anaphylactic reaction*) — Low confidence with follow-up query.
- **Chronological Case Narrative (`AR-2026-0417`):** Organized strictly by date (2019 history → Aug 2026 baseline → 15 Sep Lomarex start → 28 Sep onset → 29 Sep admission & Lomarex stop → 30 Sep endoscopy → 03 Oct initial report → 04 Oct discharge → 06 Oct aspirin restart → 14 Oct follow-up), free of opinions or unstated facts.
- **QC Checklist:** All 10 quality checks reviewed and passed.
