### Dataset Overview
- **Dimensions:** 500 rows x 16 columns
- **Numeric columns (9):** year, revenue_millions, total_prescriptions, new_prescriptions, market_share_pct, adverse_event_rate_per_1000, patient_adherence_pct, commercial_payer_pct, launch_year
- **Categorical columns (7):** drug_name, company, therapy_area, mechanism_of_action, region, channel, quarter
- **Memory:** ~0.2 MB

### Column Details
- **drug_name** (str) - 12 unique, 0% missing
- **company** (str) - 9 unique, 0% missing
- **therapy_area** (str) - 4 unique, 0% missing
- **mechanism_of_action** (str) - 11 unique, 0% missing
- **region** (str) - 5 unique, 0% missing
- **channel** (str) - 4 unique, 0% missing
- **quarter** (str) - 24 unique, 0% missing
- **year** (int64) - 6 unique, 0% missing
- **revenue_millions** (float64) - 486 unique, 0% missing
- **total_prescriptions** (int64) - 499 unique, 0% missing
- **new_prescriptions** (int64) - 497 unique, 0% missing
- **market_share_pct** (float64) - 240 unique, 0% missing
- **adverse_event_rate_per_1000** (float64) - 324 unique, 1.6% missing
- **patient_adherence_pct** (float64) - 277 unique, 15.6% missing
- **commercial_payer_pct** (float64) - 318 unique, 0% missing
- **launch_year** (int64) - 9 unique, 0% missing

### Data Quality
- **adverse_event_rate_per_1000**: 8 missing (1.6%) - minor
- **patient_adherence_pct**: 78 missing (15.6%) - moderate

### Key Statistics
- **year**: mean=2022.41, std=1.65, min=2020.0, max=2025.0
- **revenue_millions**: mean=108.3, std=76.08, min=5.0, max=368.59
- **total_prescriptions**: mean=74556.11, std=72671.59, min=1385.0, max=651471.0
- **new_prescriptions**: mean=22346.59, std=22783.43, min=220.0, max=198068.0
- **market_share_pct**: mean=16.07, std=8.66, min=3.0, max=34.9
- **adverse_event_rate_per_1000**: mean=29.63, std=23.51, min=5.0, max=120.0
- **patient_adherence_pct**: mean=72.7, std=11.79, min=38.5, max=98.0
- **commercial_payer_pct**: mean=34.08, std=14.42, min=10.2, max=65.0

### Top Correlations
- **total_prescriptions** vs **new_prescriptions**: r=0.92
- **revenue_millions** vs **total_prescriptions**: r=0.777
- **revenue_millions** vs **new_prescriptions**: r=0.757
- **revenue_millions** vs **commercial_payer_pct**: r=0.487
- **total_prescriptions** vs **commercial_payer_pct**: r=0.359

### Key Insights
- 12 drugs tracked across 5 regions, 4 therapy areas
- Oncology dominates revenue (Keytruda, Opdivo, Imbruvica)
- US region accounts for ~60% of total revenue
- Revenue strongly correlated with prescriptions (r=0.79)
- patient_adherence_pct has 13% missing - moderate concern
- No single prediction target - best for EDA and business insights