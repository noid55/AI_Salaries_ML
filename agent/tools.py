"""Tools the salary agent (Gemini with tool calling) can call.

The LLM never reads the data directly. It chooses which of these functions
to call, and writes its answer from what they return. Every function returns
a JSON-friendly dict and reports bad input as {"error": ...} instead of
raising, so the agent can correct its call.

Run this file to check the tools:
    python agent/tools.py
"""

from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "clean_salaries.csv")  # loaded once, not on every tool call

# The team's trained model (made by modelling.py): a dict with the scikit-learn
# pipeline, its input columns, the band cut-offs in USD and the band labels.
bundle = joblib.load(ROOT / "results" / "salary_band_model.joblib")

VALID_EXPERIENCE = ["EN", "MI", "SE", "EX"]
VALID_ROLES = sorted(df["job_category"].unique())


def _check_experience(experience: str) -> dict | None:
    """Return an error dict if `experience` is not a valid code, else None."""
    if experience not in VALID_EXPERIENCE:
        return {
            "error": f"Unknown experience level '{experience}'. "
                     f"Use one of: {', '.join(VALID_EXPERIENCE)} "
                     "(EN=entry, MI=mid, SE=senior, EX=executive)."
        }
    return None


def _check_role(role: str) -> dict | None:
    """Return an error dict if `role` is not a known job category, else None."""
    if role not in VALID_ROLES:
        return {
            "error": f"Unknown job category '{role}'. "
                     f"Use one of: {', '.join(VALID_ROLES)}."
        }
    return None


def salary_stats(role: str, experience: str, country: str) -> dict:
    """Median salary in USD for a job category, experience level and country.

    Args:
        role: job category, e.g. "Data Scientist".
        experience: experience level code: "EN" (entry), "MI" (mid),
            "SE" (senior) or "EX" (executive).
        country: two-letter company location code, e.g. "US", "GB", "NO".

    Returns:
        A dict with role, experience, country, median_salary_usd (None if no
        rows match) and count (number of rows the median is based on),
        or {"error": "..."} if an input is not valid.
    """
    experience = experience.upper()
    input_error = _check_experience(experience) or _check_role(role)
    if input_error:
        return input_error

    country = country.upper()
    mask = (
        (df["job_category"] == role)
        & (df["experience_level"] == experience)
        & (df["company_location"] == country)
    )
    salaries = df.loc[mask, "salary_in_usd"]

    # Median rather than mean, because salaries are right-skewed.
    # None rather than NaN, because NaN is not valid JSON.
    count = len(salaries)
    median = float(salaries.median()) if count > 0 else None

    return {
        "role": role,
        "experience": experience,
        "country": country,
        "median_salary_usd": median,
        "count": int(count),
    }


def ai_exposure(role: str) -> dict:
    """ILO GenAI exposure score (2025) for a job category.

    The score is between 0 and 1. Higher means more of the job's tasks
    could be affected by generative AI (Gmyrek et al., 2025).

    Args:
        role: job category, e.g. "Data Scientist".

    Returns:
        A dict with role, exposure_2025, exposure_sd_2025 and
        occupation_title (the ISCO occupation the score comes from).
        The values are None if the category has no score.
        Returns {"error": "..."} if the role is not a known category.
    """
    role_error = _check_role(role)
    if role_error:
        return role_error

    # The score is constant within a category, so one row is enough.
    row = df.loc[
        df["job_category"] == role,
        ["exposure_2025", "exposure_sd_2025", "occupation_title"],
    ].iloc[0]

    if pd.isna(row["exposure_2025"]):
        return {
            "role": role,
            "exposure_2025": None,
            "exposure_sd_2025": None,
            "occupation_title": None,
            "note": "No exposure score: these generic job titles could not be "
                    "mapped to an ISCO occupation.",
        }

    return {
        "role": role,
        "exposure_2025": float(row["exposure_2025"]),
        "exposure_sd_2025": float(row["exposure_sd_2025"]),
        "occupation_title": row["occupation_title"],
    }


def predict_band(
    role: str,
    experience: str,
    country: str,
    remote_ratio: int = 0,
    company_size: str = "M",
) -> dict:
    """Predicted salary band (Low / Medium / High) from the team's random forest.

    Args:
        role: job category, e.g. "Data Scientist".
        experience: "EN", "MI", "SE" or "EX".
        country: two-letter country code, e.g. "US". Used both as the
            company's location and the employee's residence.
        remote_ratio: 0 (on-site), 50 (hybrid) or 100 (remote). Default 0.
        company_size: "S", "M" or "L". Default "M".

    Returns:
        A dict with the inputs, "band", the band's salary range in USD,
        the model's probability for each band, and the assumptions made,
        or {"error": "..."} if an input is not valid.
    """
    experience, country, company_size = (
        experience.upper(), country.upper(), company_size.upper())
    input_error = _check_experience(experience) or _check_role(role)
    if input_error:
        return input_error
    if remote_ratio not in (0, 50, 100):
        return {"error": "remote_ratio must be 0, 50 or 100."}
    if company_size not in ("S", "M", "L"):
        return {"error": "company_size must be S, M or L."}

    # The model needs the exposure score as a feature, but the user should not
    # have to type it: look it up from the category (NaN for "Other").
    exposure = df.loc[df["job_category"] == role, "exposure_2025"].iloc[0]

    # One row with exactly the columns and codes the model was trained on.
    # Values the user does not give get the most common value in the data.
    row = pd.DataFrame([{
        "experience_level": experience,
        "employment_type": "FT",
        "job_category": role,
        "employee_residence": country,
        "company_location": country,
        "company_size": company_size,
        "work_year": 2025,
        "remote_ratio": remote_ratio,
        "exposure_2025": exposure,
    }])[bundle["features"]]

    model = bundle["model"]
    band = model.predict(row)[0]
    probabilities = model.predict_proba(row)[0]
    low_cut, high_cut = (round(float(c)) for c in bundle["cuts"])

    return {
        "role": role,
        "experience": experience,
        "country": country,
        "band": str(band),
        "band_ranges_usd": {
            "Low": f"up to {low_cut:,}",
            "Medium": f"{low_cut:,} to {high_cut:,}",
            "High": f"above {high_cut:,}",
        },
        # classes_ is alphabetical (High, Low, Medium), so pair them by name.
        "probabilities": {str(c): round(float(p), 2)
                          for c, p in zip(model.classes_, probabilities)},
        "assumed": "full-time, work year 2025, company and employee in the same "
                   f"country, remote_ratio={remote_ratio}, company_size={company_size}",
        "model_caveats": "Random forest, about 52% accuracy on the test set "
                         "(33% by chance). Medium is the weakest band. "
                         "Probabilities are not calibrated.",
    }


if __name__ == "__main__":
    # Expected values computed from clean_salaries.csv (30 Nov 2026).
    r = salary_stats("Data Scientist", "SE", "US")
    assert r["median_salary_usd"] == 167500.0 and r["count"] == 3434, r
    assert isinstance(r["count"], int), r

    r = salary_stats("Data Scientist", "se", "no")  # lower case is accepted
    assert r["count"] == 1, r

    r = salary_stats("Data Scientist", "SE", "XX")  # no matching rows
    assert r["count"] == 0 and r["median_salary_usd"] is None, r

    assert "error" in salary_stats("Wizard", "SE", "US")
    assert "error" in salary_stats("Data Scientist", "senior", "US")

    r = ai_exposure("Data Scientist")
    assert r["exposure_2025"] == 0.56 and isinstance(r["exposure_2025"], float), r
    assert ai_exposure("Other / Unclassified")["exposure_2025"] is None
    assert "error" in ai_exposure("Wizard")

    # Sanity check from the modelling team: this input gives High 0.47,
    # Medium 0.37, Low 0.17. Anything else means a different scikit-learn version.
    r = predict_band("Data Scientist", "SE", "US")
    assert r["band"] == "High", r
    assert r["probabilities"] == {"High": 0.47, "Low": 0.17, "Medium": 0.37}, r
    assert "band" in predict_band("Other / Unclassified", "MI", "GB")  # NaN exposure
    assert "error" in predict_band("Data Scientist", "SE", "US", remote_ratio=30)

    print("All checks passed!")
