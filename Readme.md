# Streamlytics

<div align="center">

**A modern Netflix catalog analytics dashboard built with Python and Streamlit**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Optional-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Plotly](https://img.shields.io/badge/Plotly-7.2-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/python/)

</div>

## Overview

Streamlytics explores Netflix title data and presents it through a polished, dark, Netflix-inspired dashboard. It covers the overall catalog, content type, release trends, production countries, genres, runtimes, TV seasons, maturity ratings, and a machine-learning content-type predictor.

The application uses PostgreSQL when it is available and automatically falls back to the processed CSV dataset.

## Dashboard Screenshots

### Overview

![Streamlytics overview](assets/dashboard/01-overview.png)

The overview combines headline KPIs with catalog mix and release-year trends.

### Content Analysis

![Content analysis](assets/dashboard/02-content-analysis.png)

This page highlights the distribution of movies and TV shows and the changes in content releases over time.

### Country Analysis

![Country analysis](assets/dashboard/03-country-analysis.png)

The country view identifies the leading countries associated with Netflix titles.

### Genre Analysis

![Genre analysis](assets/dashboard/04-genre-analysis.png)

The genre view ranks the most frequent genre associations in the catalog.

### Duration Analysis

![Duration analysis](assets/dashboard/05-duration-analysis.png)

This page compares movie runtimes and TV show season counts, including summary duration metrics.

### Ratings Analysis

![Ratings analysis](assets/dashboard/06-ratings-analysis.png)

The ratings view shows how Netflix titles are distributed across maturity ratings.

### Prediction

The **Prediction** view is available from the dashboard sidebar. It predicts whether a title is a Movie or TV Show from release year, maturity rating, and production country. The trained model is selected and saved by the ML notebook.

## Features

- Netflix-red and charcoal dashboard styling
- Seven navigable dashboard views
- Live KPI cards for titles, movies, TV shows, and countries
- Interactive Plotly visualizations
- Movie-vs-TV-Show prediction page in the sidebar
- Reproducible model comparison notebook and saved classifier
- PostgreSQL integration with CSV fallback
- Cached data loading for faster refreshes
- Responsive wide-screen layout
- Automatic split and aggregation of comma-separated country and genre fields

## Key Findings

| Metric | Value |
|---|---:|
| Total titles | 8,807 |
| Movies | 6,131 |
| TV Shows | 2,676 |
| Country associations | 122 |
| Peak release year | 2018 |
| Average movie duration | 99.58 minutes |
| Median movie duration | 98 minutes |
| Most common TV season count | 1 season |

For the complete cleaned dataset analysis, methodology, business insights, and recommendations, see [EDA_Report.md](EDA_Report.md).

## Machine Learning

Open [notebooks/04_machine_learning_and_prediction.ipynb](notebooks/04_machine_learning_and_prediction.ipynb) to compare representative supervised classifiers and unsupervised clustering approaches. The notebook ranks classifiers by validation macro-F1, evaluates the selected model once on a held-out test set, and saves:

- `models/content_type_classifier.joblib` — trained preprocessing and prediction pipeline used by the dashboard
- `models/content_type_metrics.json` — selection and evaluation metrics

With the current split, **Random Forest** was selected. Its held-out test results were:

| Metric | Test result |
|---|---:|
| Accuracy | 0.702 |
| Balanced accuracy | 0.744 |
| Macro-F1 | 0.692 |
| Weighted-F1 | 0.714 |

Unsupervised K-Means and MiniBatch K-Means are compared separately; their clusters are exploratory and are not used as the content-type predictor. The prediction is a catalog-format classification, not a forecast of popularity, views, or title quality. Duration and genre are excluded from model inputs to avoid obvious target leakage.

## Project Structure

```text
Streamlytics/
|-- dashboard/
|   `-- app.py
|-- src/
|   `-- content_type_model.py
|-- data/
|   |-- processed/
|   |   `-- netflix_cleaned.csv
|   `-- raw/
|       `-- netflix_titles.csv
|-- notebooks/
|   |-- 01_data_understanding.ipynb
|   |-- 02_data_cleaning.ipynb
|   |-- 03_exploratory_analysis.ipynb
|   `-- 04_machine_learning_and_prediction.ipynb
|-- screenshots/
|-- sql/
|-- models/
|   |-- content_type_classifier.joblib
|   `-- content_type_metrics.json
|-- assets/
|   `-- dashboard/
|-- EDA_Report.md
|-- Readme.md
|-- requirements.txt
`-- test_setup.py
```

## Installation

### 1. Create a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

Required for the dashboard:

- Streamlit
- Pandas
- Plotly
- SQLAlchemy
- psycopg2-binary
- python-dotenv
- scikit-learn
- joblib

## Run the Dashboard

```powershell
python -m streamlit run dashboard/app.py
```

Open:

```text
http://localhost:8501
```

If port `8501` is already in use, Streamlit can select another port or a specific port can be used:

```powershell
python -m streamlit run dashboard/app.py --server.port 8502
```

## PostgreSQL Setup

Create a `.env` file in the project root if you want to use live PostgreSQL data:

```dotenv
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=streamlytics
```

The dashboard loads the `netflix_titles` table from PostgreSQL. If the database is unavailable or the connection fails, it automatically loads `data/processed/netflix_cleaned.csv`.

The **Prediction** sidebar view requires the generated model artifact. To rebuild it, open the ML notebook, run all cells, and then refresh the Streamlit app.

## Data Cleaning

The source dataset was cleaned using the following process:

1. Loaded the raw CSV containing 8,807 records and 12 columns.
2. Replaced missing `director`, `cast`, `country`, and `rating` values with `Unknown`.
3. Converted `date_added` to datetime format.
4. Removed leading and trailing whitespace.
5. Checked for duplicate records and found none.
6. Saved the final cleaned dataset as `netflix_cleaned.csv`.

For missing-value counts and analysis methodology, see [EDA_Report.md](EDA_Report.md).

## Data Analysis

The exploratory workflow is split across three notebooks:

1. `01_data_understanding.ipynb`
2. `02_data_cleaning.ipynb`
3. `03_exploratory_analysis.ipynb`
4. `04_machine_learning_and_prediction.ipynb`

The dashboards cover all five analyses:

- Catalog content distribution
- Country-wise content distribution
- Genre analysis
- Original release-year trends
- Movie duration and TV show season analysis

## Environment Check

```powershell
python test_setup.py
```

## License

This project is for educational and portfolio use.
