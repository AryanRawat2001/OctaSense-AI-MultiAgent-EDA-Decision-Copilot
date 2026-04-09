### Dataset Overview
- **Dimensions:** 5,000 rows x 13 columns
- **Numeric columns (5):** age, tenure_months, monthly_charges, total_charges, num_support_tickets
- **Categorical columns (8):** customer_id, gender, contract_type, internet_service, payment_method, streaming_services, online_security, churn
- **Memory:** ~2.3 MB

### Column Details
- **customer_id** (str) - 5000 unique, 0% missing
- **gender** (str) - 2 unique, 0% missing
- **age** (int64) - 57 unique, 0% missing
- **tenure_months** (int64) - 72 unique, 0% missing
- **monthly_charges** (float64) - 3733 unique, 0% missing
- **total_charges** (float64) - 4950 unique, 0% missing
- **contract_type** (str) - 3 unique, 0% missing
- **internet_service** (str) - 3 unique, 0% missing
- **payment_method** (str) - 4 unique, 0% missing
- **num_support_tickets** (int64) - 9 unique, 0% missing
- **streaming_services** (str) - 2 unique, 0% missing
- **online_security** (str) - 2 unique, 0% missing
- **churn** (str) - 2 unique, 0% missing

### Data Quality
- No missing values. **Quality: Good**

### Key Statistics
- **age**: mean=45.67, std=16.25, min=18.0, max=74.0
- **tenure_months**: mean=25.52, std=18.36, min=1.0, max=72.0
- **monthly_charges**: mean=62.61, std=27.59, min=18.0, max=120.0
- **total_charges**: mean=1523.17, std=1385.52, min=15.94, max=8476.39
- **num_support_tickets**: mean=1.61, std=1.4, min=0.0, max=8.0

### Top Correlations
- **tenure_months** vs **total_charges**: r=0.794
- **monthly_charges** vs **total_charges**: r=0.492
- **tenure_months** vs **num_support_tickets**: r=-0.287
- **total_charges** vs **num_support_tickets**: r=-0.226
- **age** vs **total_charges**: r=-0.021

### Target: churn
- Classification (2 classes)
  - No: 3650 (73.0%)
  - Yes: 1350 (27.0%)