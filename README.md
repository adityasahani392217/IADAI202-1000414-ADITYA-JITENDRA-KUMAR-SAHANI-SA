<div align="center">

<img src="assets/mediscope_icon.svg" alt="MediScope AI Logo" width="76" height="76"/>

# MediScope AI: Hospital Inpatient Analytics & LOS Intelligence
### *Clinical Command Center, Statistical Benchmarking & Zero-Leakage CatBoost Bed-Day Forecasting*

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://iadai202-1000414-aditya-jitendra-kumar-sahani-sa.streamlit.app/)
[![Python 3.13](https://img.shields.io/badge/python-3.13+-0D9488.svg)](https://www.python.org/)
[![Framework: Streamlit](https://img.shields.io/badge/framework-Streamlit%201.50+-FF4B4B.svg)](https://streamlit.io/)
[![Charts: Plotly](https://img.shields.io/badge/charts-Plotly%205.22+-10234B.svg)](https://plotly.com/python/)
[![ML: CatBoost](https://img.shields.io/badge/ML-CatBoost%20Regressor-0F766E.svg)](https://catboost.ai/)
[![Data: NYS SPARCS 2021](https://img.shields.io/badge/data-2.09M%20Inpatient%20Stays-1E3A6E.svg)](https://health.data.ny.gov/)
[![Design: Clinical%20AI](https://img.shields.io/badge/design-Clinical%20AI%20Studio-0D9488.svg)]()

</div>

> **Course:** Mathematics for AI-II (Artificial Intelligence Programme)  
> **Repository Identifier:** `IADAI202-1000414-ADITYA-JITENDRA-KUMAR-SAHANI-SA`  
> **Scenario Track:** Scenario 2 — Hospital Inpatient Discharges Dashboard (*MediScope Health Analytics*)  
> **Student Developer:** Aditya Jitendra Kumar Sahani (`1000414`)  
> **Dataset Source:** New York State Department of Health — SPARCS De-Identified Inpatient Discharges (`2021`)  
> **Live Interactive Application:** [https://iadai202-1000414-aditya-jitendra-kumar-sahani-sa.streamlit.app/](https://iadai202-1000414-aditya-jitendra-kumar-sahani-sa.streamlit.app/)  
> **GitHub Repository URL:** [https://github.com/adityasahani392217/IADAI202-1000414-ADITYA-JITENDRA-KUMAR-SAHANI-SA](https://github.com/adityasahani392217/IADAI202-1000414-ADITYA-JITENDRA-KUMAR-SAHANI-SA)

---

## Table of Contents

1. [Project Overview & Clinical Mission](#1-project-overview--clinical-mission)
2. [Problem Statement & Five Research Questions (RQ1–RQ5)](#2-problem-statement--five-research-questions-rq1rq5)
3. [Dataset Architecture, Preprocessing & Cloud Mode](#3-dataset-architecture-preprocessing--cloud-mode)
4. [System Architecture & Core Clinical Logic](#4-system-architecture--core-clinical-logic)
5. [Interface Architecture & Live Screenshot Gallery](#5-interface-architecture--live-screenshot-gallery)
6. [Exploratory Data Analysis & Statistical Proof](#6-exploratory-data-analysis--statistical-proof)
7. [Zero-Leakage Machine Learning & Fairness Audit](#7-zero-leakage-machine-learning--fairness-audit)
8. [Verification & Automated Test Proof](#8-verification--automated-test-proof)
9. [Local Setup & Streamlit Community Cloud Deployment](#9-local-setup--streamlit-community-cloud-deployment)
10. [Limitations, Ethics & Academic Integrity](#10-limitations-ethics--academic-integrity)

---

## 1. Project Overview & Clinical Mission

**MediScope AI** is an end-to-end hospital inpatient analytics and machine learning platform built to help hospital administrators, bed-management teams, and healthcare operations analysts understand inpatient discharge volumes, illness severity drivers, regional facility utilisation, payer mixes, and predicted **Length of Stay (LOS)** upon admission.

Combining a memory-safe chunked preprocessing pipeline across **2,101,588 raw New York State SPARCS records** (`2,094,484` unique stays after exact deduplication), non-parametric Kruskal-Wallis and Spearman statistical tests, a zero-leakage **CatBoost Regressor** pipeline, and an **8-ward interactive Streamlit + Plotly Clinical Command Center**, MediScope AI runs seamlessly both locally on the full `2.09M` dataset and on **Streamlit Community Cloud** via compact pre-aggregated Parquet tables.

```mermaid
flowchart TD
    subgraph Clinical_Mission ["MediScope AI Clinical Analytics Mission"]
        M1["Chunked Ingestion: Process 2.10M raw SPARCS records safely in 250K-row chunks"]
        M2["Exact Profiling: Deduplicate 7,104 rows & preserve 120+ top-coded stays"]
        M3["RQ1–RQ5 Analytics: Answer diagnosis, cost, severity, hospital & payer questions"]
        M4["Zero-Leakage ML: Exclude charges, costs & disposition from admission-time LOS prediction"]
        M5["Fairness Audit: Exclude Race/Ethnicity from inputs & audit post-hoc subgroup error"]
        M6["Clinical AI Command Hub: 3-panel AI studio, persistent filters & 8 hospital wards"]
    end
```

---

## 2. Problem Statement & Five Research Questions (RQ1–RQ5)

Hospital inpatient bed bottlenecks and healthcare expenditures are heavily skewed toward high-acuity, complex-care, and long-stay admissions. Averages alone hide the gap between a typical inpatient stay (**3.0 days median**) and prolonged stays (**5.75 days mean**, skewed up to `120+` days).

```mermaid
flowchart LR
    Data["2,094,484 Verified Discharges"] --> RQ1["RQ1: Diagnosis Drivers<br>Blood cancers & psychiatric stays avg 14–23d"]
    Data --> RQ2["RQ2: Age & Gender<br>Senior & adult charge escalation"]
    Data --> RQ3["RQ3: Illness Severity<br>Extreme charges 4.6x–6x Minor cases"]
    Data --> RQ4["RQ4: Hospital & County<br>205 facilities across 58 counties"]
    Data --> RQ5["RQ5: Payment Mix<br>70.1% public coverage (Medicare + Medicaid)"]
```

| Research Question | Analytical Focus | Primary Compulsory Visualisation |
| :--- | :--- | :--- |
| **RQ1 — Diagnosis** | Which CCSR diagnoses produce the longest average stays and highest volumes? | Horizontal Bar Chart (`plot_avg_stay_by_diagnosis`) |
| **RQ2 — Demographics** | How do patient age groups and gender relate to hospital charges? | Grouped Age × Gender Charge Comparison |
| **RQ3 — Severity** | How does APR Illness Severity influence hospital charges, costs, and LOS? | Log-Scale Severity Box Plot (`plot_charges_boxplot_by_severity`) |
| **RQ4 — Hospitals** | Which facilities and counties show the highest average stay durations and bed-days? | Facility × County Heatmap (`plot_facility_county_heatmap`) |
| **RQ5 — Payers** | How do primary and secondary payment typologies relate to stay patterns and bills? | Primary Payer Donut/Pie Chart (`plot_payment_type_pie`) |

Full statistical derivations, literature citations, and hospital management takeaways are archived in [`reports/research_questions.md`](reports/research_questions.md).

---

## 3. Dataset Architecture, Preprocessing & Cloud Mode

- **Source File:** `Hospital_Inpatient_Discharges__SPARCS_De-Identified___2021_20231012.csv` (`793.81 MiB`, `33` columns, `Discharge Year = 2021`).
- **Cleaning Summary:** Removed `7,104` exact duplicate records (`0.34%`), yielding **`2,094,484` unique inpatient stays** across **`205` facilities** and **`58` counties** (including 1 privacy-redacted bucket of `10,642` records).
- **Dual-Mode Execution:** Because the raw CSV (`793.81 MiB`) and full processed Parquet (`84.66 MiB`) exceed GitHub's file limits, `.gitignore` excludes them while preserving compact full-dataset aggregates and an `80,000`-row stratified sample (`3.86 MB`) in `data/aggregates/`.

```mermaid
flowchart LR
    Raw["Raw SPARCS CSV (793.81 MiB)"] -->|"250K Chunks + Dedup"| Clean["Cleaned Parquet (2,094,484 rows)"]
    Clean -->|"Full Local Mode"| App["MediScope AI Streamlit App"]
    Clean -->|"Pre-Aggregated Tables + 80K Sample"| Cloud["data/aggregates/ (GitHub Safe)"]
    Cloud -->|"Streamlit Cloud Fallback"| App
```

---

## 4. System Architecture & Core Clinical Logic

### 4.1 Repository Structure

```text
MediScope-AI/
├── app.py                          # Clinical AI Studio Command Hub & persistent navigation
├── .streamlit/config.toml          # MediScope Teal/Navy theme tokens
├── assets/                         # Signature MediScope AI Medical-Plus SVG logo & icon
├── src/
│   ├── config.py                   # Design tokens, paths, schemas & leakage-safe ML features
│   ├── data_loader.py              # Chunked CSV reader & dual-mode local/cloud loader
│   ├── preprocessing.py            # Deduplication, currency parsing & '120 +' LOS handling
│   ├── feature_engineering.py      # Ratios, zero-division guards, IQR & newborn flags
│   ├── eda.py                      # Exact KPIs, Kruskal-Wallis/Spearman tests & aggregates
│   ├── train_model.py              # Stratified 80:20 model training & metadata export
│   ├── evaluation.py               # MAE/RMSE/R², permutation importance & fairness audit
│   ├── prediction.py               # Input schema validation & CatBoost inference wrapper
│   ├── visualizations.py           # Compulsory & diagnostic Plotly visualisations
│   ├── dashboard_state.py          # Persistent sidebar cohort filters & CSV export
│   └── utils.py                    # Hospital SVG icon engine, AI widgets & single-side CSS
├── pages/                          # 8 specialized hospital analytics & AI triage wards
├── models/                         # Serialized CatBoost pipeline (1.24 MB) & evaluation JSON
├── reports/                        # Data profile, EDA, RQ1–RQ5, ML evaluation & test reports
├── tests/                          # Pytest unit & integration suite (11 tests)
└── screenshots/                    # Verified live application screenshots
```

### 4.2 Core Clinical Formulas & Guardrails

1. **Daily Inpatient Cost Intensity:**  
   `Cost per Day = Total Costs / max(1, Length of Stay)`  
   *Statewide average:* `$4,729 / day` across all cleaned stays.
2. **Hospital Charge-to-Cost Markup Ratio:**  
   `Charge-to-Cost Ratio = Total Charges / max(1e-6, Total Costs)`  
   *Statewide average:* `3.75x` billed charges relative to reported hospital costs.
3. **Top-Coded Length of Stay Handling:**  
   SPARCS caps extreme stays at `"120 +"` (`1,559` records). `preprocessing.py` maps `"120 +"` → `120.0` alongside a dedicated boolean indicator `is_los_topcoded` so extreme long-stay patients are neither dropped nor silently corrupted.
4. **Admission-Time Leakage Guardrail:**  
   `Total Charges`, `Total Costs`, `Patient Disposition`, `CCSR Procedure Code`, `APR DRG Code`, `Race`, and `Ethnicity` are strictly excluded from `ML_FEATURES` inside `src/config.py`.

---

## 5. Interface Architecture & Live Screenshot Gallery

MediScope AI organizes hospital intelligence into a **Clinical Command Hub** (`app.py`) plus **8 specialized hospital wards** (`pages/1_Overview.py` – `pages/8_LOS_Predictor.py`), all connected by persistent global cohort filters and uniform glassmorphic AI cards over a subtle medical-plus (`+`) clinical canvas.

```mermaid
flowchart TD
    Hub["Command Hub (app.py)<br>3-Panel AI Studio + 4 KPIs + 4x2 Quick Ward Grid"] --> W1["Ward 01: Executive Overview"]
    Hub --> W2["Ward 02: Diagnosis Analytics (RQ1)"]
    Hub --> W3["Ward 03: Financial Analytics (RQ2 & RQ3)"]
    Hub --> W4["Ward 04: Hospital Performance (RQ4)"]
    Hub --> W5["Ward 05: Payment Analytics (RQ5)"]
    Hub --> W6["Ward 06: Length of Stay & Acuity"]
    Hub --> W7["Ward 07: ML Performance & Fairness"]
    Hub --> W8["Ward 08: Interactive LOS Predictor"]
```

### 5.1 Clinical AI Command Hub (`00_command_hub.png`)
Features the MediScope AI logo header, a 3-panel Clinical AI Studio (`Bed Telemetry`, `MediScope AI Clinical Coach`, `AI Triage Vault`), 4 clean glassmorphic KPI cards, and a compact 4×2 Quick Ward Access grid.

<div align="center">
<img src="screenshots/00_command_hub.png" alt="MediScope AI Clinical Command Hub" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 1: MediScope AI Command Hub showing the 3-panel Clinical AI Studio, persistent cohort filters, KPIs, and 4×2 quick-launch ward tiles.</em></p>
</div>

### 5.2 Ward 01 — Executive Overview (`01_overview.png`)
Summarizes `2,094,484` inpatient discharges across `205` facilities and `58` counties, pairing 8 clinical/financial KPIs with admission type and medical vs. surgical caseload charts.

<div align="center">
<img src="screenshots/01_overview.png" alt="Ward 01 Executive Overview" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 2: Executive Overview displaying statewide KPIs, admission channel mix, and medical vs. surgical caseload split.</em></p>
</div>

### 5.3 Ward 02 — Diagnosis Analytics (`02_diagnosis_bar.png`)
Answers **RQ1** with the compulsory horizontal bar chart ranking CCSR diagnoses by average stay duration alongside volume, charges, and severity stacks.

<div align="center">
<img src="screenshots/02_diagnosis_bar.png" alt="Ward 02 Diagnosis Analytics" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 3: Diagnosis Analytics with reliability threshold controls and compulsory RQ1 average length-of-stay ranking.</em></p>
</div>

### 5.4 Ward 03 — Financial Analytics (`03_financial_boxplot.png`)
Answers **RQ2 & RQ3** with the compulsory log-scale severity box plot, charge-to-cost comparison, and age × gender expenditure profiles.

<div align="center">
<img src="screenshots/03_financial_boxplot.png" alt="Ward 03 Financial Analytics" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 4: Financial Analytics demonstrating 4.6x–6x median charge escalation from Minor to Extreme illness severity.</em></p>
</div>

### 5.5 Ward 04 — Hospital Performance (`04_hospital_heatmap.png`)
Answers **RQ4** with the compulsory Facility × County stay-duration heatmap, regional bed-day totals (`12.04M` days), and ED share scatter analysis.

<div align="center">
<img src="screenshots/04_hospital_heatmap.png" alt="Ward 04 Hospital Performance" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 5: Hospital & County Performance featuring the interactive Facility × County stay heatmap.</em></p>
</div>

### 5.6 Ward 05 — Payment Analytics (`05_payment_pie.png`)
Answers **RQ5** with the compulsory primary payer donut chart (`Medicare 39.4%`, `Medicaid 30.7%`), charge benchmarks, and secondary payer depth.

<div align="center">
<img src="screenshots/05_payment_pie.png" alt="Ward 05 Payment Analytics" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 6: Payment Analytics contrasting primary insurer mix against billed charge distributions.</em></p>
</div>

### 5.7 Ward 06 — Length of Stay (`06_los_histogram.png`)
Visualizes the compulsory stay-duration histogram with adjustable horizon slider (`14–120` days), mean/median markers, and severity escalation.

<div align="center">
<img src="screenshots/06_los_histogram.png" alt="Ward 06 Length of Stay" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 7: Length of Stay Analytics illustrating strong right-skewness (5.83) between 3.0d median and 5.75d mean stays.</em></p>
</div>

### 5.8 Ward 07 — ML Performance & Fairness (`07_ml_performance.png`)
Benchmarks all 4 regression models on `418,897` unseen test stays, alongside permutation importance, residual diagnostics, and demographic subgroup fairness audits.

<div align="center">
<img src="screenshots/07_ml_performance.png" alt="Ward 07 ML Performance" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 8: ML Performance dashboard validating CatBoost generalization and subgroup fairness metrics.</em></p>
</div>

### 5.9 Ward 08 — Interactive LOS Predictor (`08_los_predictor.png`)
Provides one-click clinical admission presets, validated feature input controls, a **Bed Capacity & Ward Allocation Forecast** stay-horizon bar, and operational triage tiers.

<div align="center">
<img src="screenshots/08_los_predictor.png" alt="Ward 08 LOS Predictor" width="850" style="border-radius: 12px; border: 1.5px solid #0D9488; box-shadow: 0 8px 24px rgba(15,41,51,0.12);"/>
<p><em>Figure 9: Interactive LOS Predictor displaying Elderly Septicemia triage forecast (7.3 Days) with stay-horizon bar.</em></p>
</div>

---

## 6. Exploratory Data Analysis & Statistical Proof

- **Statewide Scale:** `2,094,484` verified discharges across `205` facilities and `58` counties (`62.71%` Emergency Dept. admissions; `23.53%` Surgical).
- **Right-Skewness:** Length of Stay (`mean = 5.75d`, `median = 3.0d`, `skew = 5.83`), Total Charges (`mean = $73,459`, `median = $38,527`, `skew = 17.84`), and Total Costs (`mean = $22,034`, `median = $11,623`, `skew = 27.66`).
- **Non-Parametric Significance:** Kruskal-Wallis tests confirm highly significant separation across APR severity tiers ($H = 365,804.69$ for charges; $H = 498,275.97$ for LOS, $p < 10^{-300}$), with mean LOS climbing from `2.87d` (`Minor`) to `14.56d` (`Extreme`).

Full statistical breakdowns are documented in [`reports/eda_report.md`](reports/eda_report.md).

---

## 7. Zero-Leakage Machine Learning & Fairness Audit

- **Target:** `length_of_stay` (regression, `1–120` days).
- **Split & Preprocessing:** Stratified `80:20` split (`1,675,587` train / `418,897` unseen test) with all encoders fitted solely inside scikit-learn / CatBoost `Pipeline` on `X_train`.

| Model | Train MAE | Test MAE | Train RMSE | Test RMSE | Test R² |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Dummy Regressor (Mean Baseline) | 4.5710d | 4.5710d | 8.4130d | 8.4567d | 0.0000 |
| Ridge Regression | 3.5711d | 3.5700d | 7.2678d | 7.3021d | 0.2544 |
| Random Forest Regressor | 3.2998d | 3.3005d | 6.8663d | 6.9064d | 0.3330 |
| **CatBoost Regressor (Selected)** | **3.2551d** | **3.2544d** | **6.7716d** | **6.8006d** | **0.3533** |

Full diagnostics, permutation importance rankings, admission-only sensitivity experiments, and subgroup error audits are documented in [`reports/model_evaluation.md`](reports/model_evaluation.md).

---

## 8. Verification & Automated Test Proof

| Verification Layer | Scope Covered | Result |
| :--- | :--- | :---: |
| **Pytest Unit & Integration Suite** (`tests/`) | Currency/LOS parsing, deduplication, ratio zero-division guards, cloud sample & aggregate tables, input validation, end-to-end CatBoost inference | **11 / 11 Passed** |
| **Streamlit `AppTest` Suite** | Full render verification across `app.py` and all 8 modules in `pages/*.py` plus interactive preset & predictor submission | **9 / 9 Pages OK** |
| **Headless Visual Verification** | Desktop (`1440×1024`) live browser rendering of all 9 screens (`00_command_hub.png` – `08_los_predictor.png`) | **Verified** |

Detailed test outputs are recorded in [`reports/testing_report.md`](reports/testing_report.md).

---

## 9. Local Setup & Streamlit Community Cloud Deployment

### 9.1 Running Locally

```bash
# 1. Clone the repository
git clone https://github.com/adityasahani392217/IADAI202-1000414-ADITYA-JITENDRA-KUMAR-SAHANI-SA.git
cd IADAI202-1000414-ADITYA-JITENDRA-KUMAR-SAHANI-SA

# 2. Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1    # Windows PowerShell
# source .venv/bin/activate     # macOS / Linux

# 3. Install dependencies and run tests
pip install -r requirements.txt
pytest tests/ -v

# 4. Launch MediScope AI
streamlit run app.py
```

*(Optional Full-Dataset Pipeline)* Place `Hospital_Inpatient_Discharges__SPARCS_De-Identified___2021_20231012.csv` in `data/raw/` (or set `MEDISCOPE_DATA_PATH`) and run `python -m src.preprocessing`, `python -m src.eda`, and `python -m src.train_model`.

### 9.2 Deploying on Streamlit Community Cloud

1. Ensure `app.py`, `pages/`, `src/`, `assets/`, `data/aggregates/`, `models/`, `requirements.txt`, and `.streamlit/config.toml` are pushed to `main`.
2. Connect repository `adityasahani392217/IADAI202-1000414-ADITYA-JITENDRA-KUMAR-SAHANI-SA` on [share.streamlit.io](https://share.streamlit.io/) with branch `main` and main file path `app.py`.
3. **Live App:** [https://iadai202-1000414-aditya-jitendra-kumar-sahani-sa.streamlit.app/](https://iadai202-1000414-aditya-jitendra-kumar-sahani-sa.streamlit.app/)

---

## 10. Limitations, Ethics & Academic Integrity

- **Limitations:** Single-year dataset (`2021` pandemic period); `120 +` right-censoring; gross billed charges vs. net payer reimbursement; principal CCSR diagnosis without longitudinal clinical vitals or lab series.
- **Ethical Governance:** Strictly de-identified public records (`SPARCS De-Identified Data Terms of Use`). `Race` and `Ethnicity` are excluded from model inputs, and subgroup fairness audits (`-0.45d` mean bias observed for Black/African American stays) require human-in-the-loop oversight for bed-capacity planning only—never clinical or restrictive care decisions.
- **Academic Submission:** Developed by **Aditya Jitendra Kumar Sahani (`1000414`)** for **Mathematics for AI-II (`IADAI202`)**.
