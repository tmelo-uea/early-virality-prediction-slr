# Replication Package — Early Virality Prediction SLR (2015–2025)

> **Paper:** From Feature Engineering to GNNs and LLMs: A Systematic Review of Intelligent Systems for Early Virality Prediction in Social Media (2015–2025)
>
> **Authors:** Sthefany da Silva, Tiago de Melo, Carlos Maurício
>
> **Institution:** Universidade do Estado do Amazonas, Manaus, Brazil
>
> **Target journal:** Expert Systems with Applications (Elsevier)
>
> **Status:** Under review

---

## Repository structure

```
.
├── data/
│   ├── search/
│   │   ├── combined_records.csv        # 306 deduplicated records after search
│   │   ├── scopus_export.csv           # Raw Scopus export (285 records)
│   │   └── ieee_export.csv             # Raw IEEE Xplore export (25 records)
│   ├── screening/
│   │   ├── pre_screening.csv           # 288 records after pre-screening
│   │   └── screening_phase1.csv        # Phase 1 decisions (AI + human reviewer)
│   └── extraction/
│       ├── extraction_data.csv         # Abstract-level extraction — 159 articles
│       └── extraction_fulltext.csv     # Full-text extraction — 58 articles
├── scripts/
│   ├── screening_classifier.py         # AI-assisted Phase 1 triage classifier
│   ├── fase2_screening.py              # Phase 2 screening logic
│   ├── extracao_dados.py               # Abstract-level data extraction
│   └── generate_figures.py             # Figure generation (Figures 2 and 3)
└── figures/
    ├── fig_prisma.pdf                  # Figure 1 — PRISMA 2020 flow diagram
    ├── fig_yearly.pdf                  # Figure 2 — Annual distribution of articles
    └── fig_evolution.pdf               # Figure 3 — Methodological evolution by era
```

---

## Data description

### `data/extraction/extraction_data.csv`

Abstract-level extraction for all 159 included articles. Fields:

| Column | Description |
|---|---|
| ID | Article identifier (A001–A300 range) |
| Year | Publication year |
| Title | Article title |
| DOI | Digital Object Identifier |
| Platform | Social media platform(s) studied |
| Primary_Approach | Primary methodological category |
| Task | Prediction task formulation |
| Observation_Window | Early window (if stated in abstract) |
| Primary_Metric | Evaluation metric (if stated in abstract) |

### `data/extraction/extraction_fulltext.csv`

Targeted full-text extraction for 58 open-access articles, prioritising GNN-based, LLM-based, and 2023–2025 studies. Fields:

| Column | Description |
|---|---|
| ID | Article identifier |
| FT_Dataset_Name | Dataset name(s) used |
| FT_Dataset_Size | Dataset size (records/cascades) |
| FT_Dataset_Public | Whether dataset is publicly available |
| FT_Observation_Window | Exact observation window value |
| FT_Window_Type | Window type: temporal / pre-publication / fractional / k-observation |
| FT_Primary_Metric | Primary evaluation metric |
| FT_Primary_Metric_Value | Reported metric value |
| FT_Secondary_Metric | Secondary metric(s) |
| FT_Baseline_Methods | Baseline methods compared against |
| FT_Early_Definition | Authors' operational definition of "early" |
| FT_Notes | Extraction notes |

### `data/screening/screening_phase1.csv`

Phase 1 screening decisions for 288 records. Includes decisions from the AI-assisted triage stream and the human reviewer, plus the final resolved decision and conflict type.

---

## Reproducing the figures

Figures 2 and 3 can be regenerated from `extraction_data.csv`:

```bash
pip install pandas matplotlib
python scripts/generate_figures.py
```

Output: `fig_yearly.pdf` and `fig_evolution.pdf`

---

## Screening classifier

The AI-assisted triage classifier used in Phase 1 is available in `scripts/screening_classifier.py`. It requires an Anthropic API key:

```bash
pip install anthropic pandas
export ANTHROPIC_API_KEY=your_key_here
python scripts/screening_classifier.py
```

The classifier labelled each record as *Include*, *Exclude*, or *Uncertain* based on the title, abstract, and keywords. All decisions were subsequently verified by a human reviewer.

---

## Citation

If you use this replication package, please cite the paper:

```
da Silva, S., de Melo, T., & Maurício, C. (2026). From Feature Engineering to GNNs
and LLMs: A Systematic Review of Intelligent Systems for Early Virality Prediction
in Social Media (2015–2025). Expert Systems with Applications. Under review.
```

---

## License

The scripts and data files in this repository are released under the
[MIT License](LICENSE). The figures are part of the submitted manuscript and
are subject to the journal's copyright policy upon acceptance.
