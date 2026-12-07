# What Makes Countries Happy? A Data Analysis of the World Happiness Report

Data analytics project for the Data Management course. The project combines World Happiness Report data for report years 2015–2026, cleans it with Python and analyzes it in a Power BI dashboard.

## Data sources

- **Kaggle – World Happiness Report** (2015.csv – 2019.csv): https://www.kaggle.com/datasets/unsdsn/world-happiness
- **World Happiness Report 2026** (WHR26_Data_Figure_2.1.xlsx): https://worldhappiness.report

## Repository structure

```
data/
  raw/       original files, unchanged
  clean/     happiness_clean.csv and happiness_clean.xlsx (1,804 rows, 165 countries, 2015–2026)
notebooks/
  clean_data.py   cleaning and merging script
powerbi/
  happiness_dashboard.pbix   Power BI dashboard
  happiness_dashboard.pdf    PDF export of the dashboard
```

## Workflow

1. **Excel:** first look at the raw files and list of data quality issues
2. **Python (pandas, pycountry):** standardize column and country names, fix the year offset of the official file, merge both sources, add region and ISO country codes, run quality checks
3. **Power BI:** world map, correlation of each factor with happiness, trends for Turkey and by region

## How to run the cleaning script

```
pip install pandas openpyxl pycountry
python notebooks/clean_data.py
```

On Windows, use `py` instead of `python` if the `python` command is not found.

## Dashboard

Publishing to the web was disabled by the university's Power BI administrator. Open `powerbi/happiness_dashboard.pbix` in Power BI Desktop for the interactive version, or see `powerbi/happiness_dashboard.pdf`.

## Main finding

In 2026, social support has the strongest relationship with happiness (r = 0.81), followed by GDP per capita (0.74) and healthy life expectancy (0.68). Generosity shows almost no relationship (0.04).
