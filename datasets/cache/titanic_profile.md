### Dataset Overview
- **Dimensions:** 891 rows x 12 columns
- **Numeric columns (8):** PassengerId, Survived, Pclass, Age, SibSp, Parch, Ticket, Fare
- **Categorical columns (4):** Name, Sex, Cabin, Embarked
- **Memory:** ~0.2 MB

### Column Details
- **PassengerId** (int64) - 891 unique, 0% missing
- **Survived** (int64) - 2 unique, 0% missing
- **Pclass** (int64) - 3 unique, 0% missing
- **Name** (str) - 16 unique, 0% missing
- **Sex** (str) - 2 unique, 0% missing
- **Age** (float64) - 393 unique, 20.0% missing
- **SibSp** (int64) - 5 unique, 0% missing
- **Parch** (int64) - 4 unique, 0% missing
- **Ticket** (int64) - 891 unique, 0% missing
- **Fare** (float64) - 829 unique, 0% missing
- **Cabin** (str) - 138 unique, 82.8% missing
- **Embarked** (str) - 3 unique, 0% missing

### Data Quality
- **Age**: 178 missing (20.0%) - moderate
- **Cabin**: 738 missing (82.8%) - severe

### Key Statistics
- **PassengerId**: mean=446.0, std=257.35, min=1.0, max=891.0
- **Survived**: mean=0.3, std=0.46, min=0.0, max=1.0
- **Pclass**: mean=2.35, std=0.82, min=1.0, max=3.0
- **Age**: mean=29.14, std=14.3, min=0.5, max=76.2
- **SibSp**: mean=0.65, std=0.99, min=0.0, max=4.0
- **Parch**: mean=0.51, std=0.84, min=0.0, max=3.0
- **Ticket**: mean=512713.04, std=285409.04, min=11301.0, max=999237.0
- **Fare**: mean=31.34, std=35.38, min=3.0, max=183.8

### Top Correlations
- **Pclass** vs **Fare**: r=-0.779
- **Pclass** vs **Age**: r=-0.418
- **Age** vs **Fare**: r=0.356
- **Survived** vs **Pclass**: r=-0.082
- **PassengerId** vs **Parch**: r=0.064

### Target: Survived
- Classification (2 classes)
  - 0: 627 (70.4%)
  - 1: 264 (29.6%)