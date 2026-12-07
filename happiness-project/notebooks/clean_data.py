"""
World Happiness Report - data cleaning script

Input : data/raw/2015.csv ... 2019.csv   (Kaggle, one file per report year)
        data/raw/WHR26_Data_Figure_2.1.xlsx   (official WHR 2026 data file)
Output: data/clean/happiness_clean.csv   (one row per country per report year)
"""

from pathlib import Path

import pandas as pd
import pycountry

# ---------------------------------------------------------------------------
# STEP 0 - Folder locations
# The script lives in "notebooks", so the project folder is one level up.
# ---------------------------------------------------------------------------
PROJECT = Path(__file__).resolve().parent.parent
RAW = PROJECT / "data" / "raw"
CLEAN = PROJECT / "data" / "clean"

# The final column names every source will be converted to
FACTORS = ["gdp", "social_support", "health", "freedom", "generosity", "corruption"]
STANDARD = ["country", "year", "rank", "score"] + FACTORS

# ---------------------------------------------------------------------------
# STEP 1 - Column name dictionaries
# Each file calls the same variable something different.
# These dictionaries translate every old name to one standard name.
# ---------------------------------------------------------------------------
RENAME_2015_2016 = {
    "Country": "country",
    "Happiness Rank": "rank",
    "Happiness Score": "score",
    "Economy (GDP per Capita)": "gdp",
    "Family": "social_support",
    "Health (Life Expectancy)": "health",
    "Freedom": "freedom",
    "Generosity": "generosity",
    "Trust (Government Corruption)": "corruption",
}

RENAME_2017 = {
    "Country": "country",
    "Happiness.Rank": "rank",
    "Happiness.Score": "score",
    "Economy..GDP.per.Capita.": "gdp",
    "Family": "social_support",
    "Health..Life.Expectancy.": "health",
    "Freedom": "freedom",
    "Generosity": "generosity",
    "Trust..Government.Corruption.": "corruption",
}

RENAME_2018_2019 = {
    "Country or region": "country",
    "Overall rank": "rank",
    "Score": "score",
    "GDP per capita": "gdp",
    "Social support": "social_support",
    "Healthy life expectancy": "health",
    "Freedom to make life choices": "freedom",
    "Generosity": "generosity",
    "Perceptions of corruption": "corruption",
}

RENAME_OFFICIAL = {
    "Country name": "country",
    "Rank": "rank",
    "Life evaluation (3-year average)": "score",
    "Explained by: Log GDP per capita": "gdp",
    "Explained by: Social support": "social_support",
    "Explained by: Healthy life expectancy": "health",
    "Explained by: Freedom to make life choices": "freedom",
    "Explained by: Generosity": "generosity",
    "Explained by: Perceptions of corruption": "corruption",
}

RENAME_BY_YEAR = {
    2015: RENAME_2015_2016,
    2016: RENAME_2015_2016,
    2017: RENAME_2017,
    2018: RENAME_2018_2019,
    2019: RENAME_2018_2019,
}

# ---------------------------------------------------------------------------
# STEP 2 - Read the five Kaggle files and give them the same columns
# na_values="N/A" tells pandas that the text "N/A" (2018, United Arab
# Emirates) is a missing value, so the column stays numeric.
# ---------------------------------------------------------------------------
kaggle_parts = []
for year, rename in RENAME_BY_YEAR.items():
    df = pd.read_csv(RAW / f"{year}.csv", na_values="N/A")
    df = df.rename(columns=rename)
    df["year"] = year  # the files have no year column, so we add it
    kaggle_parts.append(df[STANDARD])
    print(f"{year}.csv: {len(df)} rows")

kaggle = pd.concat(kaggle_parts, ignore_index=True)

# ---------------------------------------------------------------------------
# STEP 3 - Read the official file
# Its "Year" is the data year, one behind the report year, so we add 1.
# We keep report years 2020-2026 only: earlier years are covered by Kaggle,
# and the official file has no factor values for them anyway.
# ---------------------------------------------------------------------------
official = pd.read_excel(RAW / "WHR26_Data_Figure_2.1.xlsx")
official = official.rename(columns=RENAME_OFFICIAL)
official["year"] = official["Year"] + 1
official = official[official["year"] >= 2020][STANDARD]
print(f"Official file: {len(official)} rows for report years 2020-2026")

# ---------------------------------------------------------------------------
# STEP 4 - Combine both sources into one long table
# ---------------------------------------------------------------------------
data = pd.concat([kaggle, official], ignore_index=True)
print(f"Combined: {len(data)} rows, {data['country'].nunique()} different country names")

# ---------------------------------------------------------------------------
# STEP 5 - Standardize country names
# The same country is written differently across files. Without this step
# "Turkey" and "Türkiye" would be treated as two different countries.
# ---------------------------------------------------------------------------
COUNTRY_FIXES = {
    "Türkiye": "Turkey",
    "Czech Republic": "Czechia",
    "Russian Federation": "Russia",
    "Republic of Korea": "South Korea",
    "Republic of Moldova": "Moldova",
    "Viet Nam": "Vietnam",
    "Lao PDR": "Laos",
    "Macedonia": "North Macedonia",
    "Swaziland": "Eswatini",
    "Côte d’Ivoire": "Ivory Coast",
    "Congo": "Congo (Brazzaville)",
    "DR Congo": "Congo (Kinshasa)",
    "Hong Kong S.A.R., China": "Hong Kong",
    "Hong Kong SAR of China": "Hong Kong",
    "Taiwan Province of China": "Taiwan",
    "Trinidad & Tobago": "Trinidad and Tobago",
    "Northern Cyprus": "North Cyprus",
    "Palestinian Territories": "Palestine",
    "State of Palestine": "Palestine",
    "Somaliland region": "Somaliland Region",
}
data["country"] = data["country"].str.strip().replace(COUNTRY_FIXES)
print(f"After fixing names: {data['country'].nunique()} different countries")

# ---------------------------------------------------------------------------
# STEP 6 - Add a region for every country
# Only the 2015 and 2016 files contain a region. We build a
# country -> region lookup from them and apply it to all years.
# ---------------------------------------------------------------------------
region_parts = [
    pd.read_csv(RAW / f"{year}.csv")[["Country", "Region"]] for year in (2015, 2016)
]
regions = pd.concat(region_parts).drop_duplicates()
regions["Country"] = regions["Country"].str.strip().replace(COUNTRY_FIXES)
region_lookup = regions.drop_duplicates("Country").set_index("Country")["Region"]

# Countries that never appear in the 2015/2016 files
region_lookup["Gambia"] = "Sub-Saharan Africa"
region_lookup["Maldives"] = "Southern Asia"

data["region"] = data["country"].map(region_lookup)

# ---------------------------------------------------------------------------
# STEP 7 - Add ISO country codes (TUR, FIN, ...)
# Power BI maps place countries more reliably by code than by name.
# A few territories have no official ISO code, so we set them by hand.
# ---------------------------------------------------------------------------
ISO_MANUAL = {
    "Kosovo": "XKX",  # widely used unofficial code
    "Congo (Brazzaville)": "COG",
    "Congo (Kinshasa)": "COD",
    "Ivory Coast": "CIV",
    "Laos": "LAO",
    "Palestine": "PSE",
    "Russia": "RUS",
    "Turkey": "TUR",
    "North Cyprus": None,  # no ISO code, will not appear on the map
    "Somaliland Region": None,  # no ISO code, will not appear on the map
}


def iso_code(name):
    if name in ISO_MANUAL:
        return ISO_MANUAL[name]
    try:
        return pycountry.countries.lookup(name).alpha_3
    except LookupError:
        return None


data["iso3"] = data["country"].map(iso_code)

# ---------------------------------------------------------------------------
# STEP 8 - Tidy the values
# Round to 3 decimals (the 2017 file has values like 7.53700017929077),
# make sure rank and year are whole numbers, and sort the table.
# Zeros are kept: they are real values, not missing data.
# ---------------------------------------------------------------------------
data[["score"] + FACTORS] = data[["score"] + FACTORS].round(3)
data["rank"] = data["rank"].astype(int)
data["year"] = data["year"].astype(int)

data = data[["country", "iso3", "region", "year", "rank", "score"] + FACTORS]
data = data.sort_values(["year", "rank", "country"]).reset_index(drop=True)

# ---------------------------------------------------------------------------
# STEP 9 - Quality checks
# The script stops with an error if something is wrong.
# ---------------------------------------------------------------------------
assert not data.duplicated(["country", "year"]).any(), "A country appears twice in one year"
assert data["score"].notna().all(), "Missing happiness score"
assert data["region"].notna().all(), "A country has no region"

print("\nRows per year:")
print(data.groupby("year").size().to_string())
print("\nMissing values per column:")
print(data.isna().sum().to_string())
print("\nCountries without an ISO code:", sorted(data.loc[data["iso3"].isna(), "country"].unique()))

# ---------------------------------------------------------------------------
# STEP 10 - Save the clean table
# utf-8-sig makes special characters open correctly in Excel.
# ---------------------------------------------------------------------------
CLEAN.mkdir(parents=True, exist_ok=True)
output = CLEAN / "happiness_clean.csv"
data.to_csv(output, index=False, encoding="utf-8-sig")
print(f"\nSaved {len(data)} rows to {output}")
data.to_excel(CLEAN / "happiness_clean.xlsx", index=False)
print("Also saved an Excel copy: happiness_clean.xlsx")