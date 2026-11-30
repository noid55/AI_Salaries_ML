# 1. Imports
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from Wash_data import wash_data

# 2. Load data
# we want to avoid silent type errors, so we use dtype to fix column data type.
# The data type should reflect the meaning of the column, not just it's appearance. For example, a column of numbers may be an identifyer rather than a quantity.
# dtype, parse_dates, na_values, encoding: arguments mentioned in lecture week 40

# Loading Salaries dataset
salary_df = pd.read_csv(
    "Salaries.csv",
    index_col=0,
    encoding="utf-8",
    dtype={
        "experience_level": "string",
        "employment_type": "string",
        "job_title": "string",
        "salary_currency": "string",
        "employee_residence": "string",
        "company_location": "string",
        "company_size": "string",
    },
)

# Loading exposure dataset
exposure_df = pd.read_csv(
    "Exposure.csv",
    encoding="utf-8",
    index_col=0,
    dtype={
        "label4d": "string",
        "label1d": "string",
        "Title": "string",
        "Task_ISCO": "string",
        "potential23": "string",
        "potential25": "string",
    },
)

# Reasoning for dtype choices:
# Job titles and other classifications are labels, not quantities.
# Salary amounts, scores, and years should remain numeric.
# We have not found any na types, so we did not use this argument.

# Inspect the imported data
print(salary_df.shape) #to check nothing was lost
print(salary_df.info()) #to see the types and the missing values together

print(exposure_df.shape)
print(exposure_df.info())

'''
the exposure dataset contains 6 null values
    score_2023: row 2026, 2306
    predicted_score_2025_gpt4o: row 1782, 2103, 2897
    predicted_score_2025_gemini: row 776
    
    To create a separate cleaned DataFrame that drops the rows with missing values:
    
        comparison_df = df.dropna(
        subset=[
            "score_2023",
            "gpt_prediction_2025",
            "gemini_prediction_2025"
        ]
    ).copy()    
'''


# 3. Explore data


# 4. Clean data
if __name__ == '__main__':

    clean_salary_df = wash_data(salary_df)
    print(clean_salary_df.shape)
    print(clean_salary_df["job_category"].value_counts(dropna=False))



# 5. Prepare analysis data

# 5a. One row per ISCO occupation (occupation-level scores are repeated on each task row)
exposure_occ = (
    exposure_df
    .groupby("ISCO_08", as_index=False)
    .agg(
        occupation_title=("Title", "first"),
        major_group=("label1d", "first"),
        exposure_2025=("mean_score_2025", "first"),
        exposure_sd_2025=("SD_2025", "first"),
        exposure_2023=("mean_score_2023", "first"),
    )
)
print(exposure_occ.shape)                      # expect (427, 6)
assert exposure_occ["ISCO_08"].is_unique

# Merge very small categories into related larger ones (for modelling)
CATEGORY_MERGES = {
    "NLP": "ML Engineer",
    "Computer Vision": "ML Engineer",
    "Database & Network Engineer": "DevOps & Infrastructure Engineer",
}
clean_salary_df["job_category_detailed"] = clean_salary_df["job_category"]   # keep the original
clean_salary_df["job_category"] = clean_salary_df["job_category"].replace(CATEGORY_MERGES)
print(clean_salary_df["job_category"].value_counts())


# 5b. Bridge: job category -> ISCO code
CATEGORY_TO_ISCO = {
    "Data Analyst": 2511,
    "AI Architect": 2511,
    "Data Engineer": 2519,
    "Data Scientist": 2120,
    "Research Scientist": 2120,
    "ML Engineer": 2512,
    "AI Engineer": 2512,
    "Software Engineer": 2512,
    "Computer Vision": 2512,
    "NLP": 2512,
    "DevOps & Infrastructure Engineer": 2522,
    "Database & Network Engineer": 2529,
    "Analytics Manager": 1330,
    # "Other / Unclassified" deliberately left out: no single ISCO code fits
}
category_isco = pd.DataFrame(
    {"job_category": list(CATEGORY_TO_ISCO), "ISCO_08": list(CATEGORY_TO_ISCO.values())}
)
assert category_isco["ISCO_08"].isin(exposure_occ["ISCO_08"]).all()

# 5c. Join the exposure scores onto the salary rows
df = (
    clean_salary_df
    .merge(category_isco, on="job_category", how="left")
    .merge(
        exposure_occ[["ISCO_08", "occupation_title", "exposure_2025", "exposure_sd_2025"]],
        on="ISCO_08", how="left", validate="m:1",
    )
)
assert len(df) == len(clean_salary_df)         # the join must not add or lose rows
print(df["exposure_2025"].isna().mean())       # ~0.24, the "Other" rows

df.to_csv("clean_salaries.csv", index=False)   # freezes the dataset - we will be working with this se from now :)

# 6. Analyze
# Calculate grouped statistics

# 7. Visualize
# Create charts, plots

# 8. Conclusions
# Summarize the findings in markdown cells