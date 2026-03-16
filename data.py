"""Labor market data generation module.

Generates realistic sample labor market data for analysis including
unemployment rates, labor force participation, wages, and employment
by sector across US states over multiple years.
"""

import pandas as pd
import numpy as np


def generate_labor_data(seed=42):
    """Generate a comprehensive labor market dataset.

    Returns a DataFrame with monthly labor statistics by state (2019-2025).
    """
    rng = np.random.default_rng(seed)

    states = [
        "California", "Texas", "Florida", "New York", "Pennsylvania",
        "Illinois", "Ohio", "Georgia", "North Carolina", "Michigan",
        "New Jersey", "Virginia", "Washington", "Arizona", "Massachusetts",
        "Tennessee", "Indiana", "Missouri", "Maryland", "Colorado",
    ]

    years = range(2019, 2026)
    months = range(1, 13)

    records = []
    for state in states:
        base_unemployment = rng.uniform(3.0, 6.0)
        base_participation = rng.uniform(58.0, 68.0)
        base_wage = rng.uniform(45000, 85000)
        base_labor_force = rng.integers(2_000_000, 12_000_000)

        for year in years:
            for month in months:
                if year == 2025 and month > 3:
                    continue

                # COVID shock in 2020
                covid_bump = 0
                if year == 2020 and month >= 3:
                    covid_bump = max(0, 8.0 * np.exp(-0.15 * (month - 4)))
                if year == 2021:
                    covid_bump = max(0, 2.0 * np.exp(-0.1 * month))

                unemployment = np.clip(
                    base_unemployment + covid_bump + rng.normal(0, 0.4), 2.0, 16.0
                )

                participation_dip = -3.0 if (year == 2020 and 3 <= month <= 8) else 0
                participation = np.clip(
                    base_participation + participation_dip + rng.normal(0, 0.3),
                    50.0, 75.0,
                )

                wage_growth = 1.0 + 0.03 * (year - 2019) + 0.002 * month
                avg_annual_wage = base_wage * wage_growth + rng.normal(0, 1000)

                labor_force = int(
                    base_labor_force * (1 + 0.005 * (year - 2019))
                    + rng.integers(-50000, 50000)
                )
                employed = int(labor_force * (1 - unemployment / 100))

                records.append({
                    "state": state,
                    "year": year,
                    "month": month,
                    "date": pd.Timestamp(year, month, 1),
                    "unemployment_rate": round(unemployment, 2),
                    "labor_force_participation": round(participation, 2),
                    "labor_force": labor_force,
                    "employed": employed,
                    "unemployed": labor_force - employed,
                    "avg_annual_wage": round(avg_annual_wage, 2),
                })

    return pd.DataFrame(records)


def generate_sector_data(seed=42):
    """Generate employment-by-sector data."""
    rng = np.random.default_rng(seed)

    sectors = [
        "Healthcare", "Technology", "Manufacturing", "Retail",
        "Education", "Finance", "Construction", "Hospitality",
        "Transportation", "Government",
    ]

    years = range(2019, 2026)
    records = []

    for sector in sectors:
        base_employment = rng.integers(5_000_000, 20_000_000)
        base_wage = rng.uniform(35000, 120000)

        for year in years:
            growth = 1 + rng.uniform(-0.02, 0.04)
            if year == 2020:
                if sector in ("Hospitality", "Retail"):
                    growth = 0.80
                elif sector in ("Healthcare", "Technology"):
                    growth = 1.02

            base_employment = int(base_employment * growth)
            wage = base_wage * (1 + 0.03 * (year - 2019)) + rng.normal(0, 500)

            records.append({
                "sector": sector,
                "year": year,
                "employment": base_employment,
                "avg_annual_wage": round(wage, 2),
                "job_openings": int(base_employment * rng.uniform(0.03, 0.08)),
                "quits_rate": round(rng.uniform(1.5, 4.0), 2),
            })

    return pd.DataFrame(records)
