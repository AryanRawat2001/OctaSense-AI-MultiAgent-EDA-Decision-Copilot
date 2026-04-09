### Dataset Overview
- **Dimensions:** 500 rows x 15 columns
- **Numeric columns (9):** year, launch_year, revenue_millions, patient_count, adherence_pct, adverse_event_rate, cost_per_patient_usd, physician_nps, market_access_score
- **Categorical columns (6):** drug_name, company, therapy_area, indication, region, quarter
- **Memory:** ~0.2 MB

### Column Details
- **drug_name** (str) - 8 unique, 0% missing
- **company** (str) - 6 unique, 0% missing
- **therapy_area** (str) - 5 unique, 0% missing
- **indication** (str) - 7 unique, 0% missing
- **region** (str) - 5 unique, 0% missing
- **quarter** (str) - 4 unique, 0% missing
- **year** (int64) - 4 unique, 0% missing
- **launch_year** (int64) - 6 unique, 0% missing
- **revenue_millions** (float64) - 494 unique, 0% missing
- **patient_count** (int64) - 498 unique, 0% missing
- **adherence_pct** (float64) - 301 unique, 0% missing
- **adverse_event_rate** (float64) - 291 unique, 2.4% missing
- **cost_per_patient_usd** (float64) - 479 unique, 0% missing
- **physician_nps** (float64) - 339 unique, 8.0% missing
- **market_access_score** (float64) - 314 unique, 0% missing

### Data Quality
- **adverse_event_rate**: 12 missing (2.4%) - minor
- **physician_nps**: 40 missing (8.0%) - moderate

### Key Statistics
- **year**: mean=2022.51, std=1.11, min=2021.0, max=2024.0
- **launch_year**: mean=2011.21, std=5.15, min=2002.0, max=2017.0
- **revenue_millions**: mean=192.73, std=128.79, min=31.27, max=620.89
- **patient_count**: mean=27657.03, std=24004.68, min=1552.0, max=108260.0
- **adherence_pct**: mean=73.42, std=11.94, min=40.1, max=99.0
- **adverse_event_rate**: mean=26.41, std=14.94, min=2.0, max=65.3
- **cost_per_patient_usd**: mean=2576.73, std=1987.07, min=256.0, max=8983.0
- **physician_nps**: mean=44.85, std=19.98, min=-10.0, max=93.4

### Top Correlations
- **revenue_millions** vs **patient_count**: r=0.821
- **revenue_millions** vs **cost_per_patient_usd**: r=0.673
- **patient_count** vs **cost_per_patient_usd**: r=0.556
- **launch_year** vs **revenue_millions**: r=-0.168
- **launch_year** vs **patient_count**: r=-0.135

### Key Insights
- 8 drugs from 6 companies across 5 therapy areas and 5 regions
- Focus on patient outcomes: adherence, adverse events, physician NPS, cost
- BMS drugs (Eliquis, Opdivo, Revlimid) represent largest portfolio share
- Physician NPS has 8% missing - survey non-response bias possible
- No single target - EDA/insights dataset focused on outcomes analysis