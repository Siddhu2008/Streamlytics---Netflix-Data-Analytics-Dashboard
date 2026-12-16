import os
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src.content_type_model import prediction_frame


st.set_page_config(
    page_title="Streamlytics | Netflix Analytics",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_dotenv()


COLORS = {
    "red": "#E50914",
    "red_dark": "#B20710",
    "ink": "#0B0B0F",
    "panel": "#15151A",
    "panel_2": "#1D1D24",
    "text": "#F7F7F8",
    "muted": "#A8A8B3",
    "border": "#292932",
}


st.markdown(
    f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

        :root {{
            --netflix-red: {COLORS["red"]};
            --ink: {COLORS["ink"]};
            --panel: {COLORS["panel"]};
        }}

        html, body, [class*="css"] {{
            font-family: "DM Sans", sans-serif;
        }}

        .stApp {{
            background:
                radial-gradient(circle at 85% 0%, rgba(229, 9, 20, 0.12), transparent 24rem),
                linear-gradient(135deg, #09090c 0%, #101014 100%);
            color: {COLORS["text"]};
        }}

        [data-testid="stSidebar"] {{
            background: rgba(10, 10, 13, 0.96);
            border-right: 1px solid {COLORS["border"]};
        }}

        [data-testid="stSidebar"] > div:first-child {{
            padding-top: 1.25rem;
        }}

        [data-testid="stHeader"] {{
            background: transparent;
        }}

        section.main > div {{
            max-width: 1480px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }}

        .block-container {{
            padding-left: 2.25rem;
            padding-right: 2.25rem;
        }}

        .brand {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
            margin-bottom: 1.25rem;
        }}

        .brand-mark {{
            display: grid;
            place-items: center;
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: linear-gradient(145deg, #ff1c28, #a90009);
            color: white;
            font-size: 1.35rem;
            font-weight: 800;
            box-shadow: 0 8px 25px rgba(229, 9, 20, 0.28);
        }}

        .brand-name {{
            color: white;
            font-size: 1.18rem;
            font-weight: 800;
            letter-spacing: 0.02em;
        }}

        .brand-name span {{
            color: {COLORS["red"]};
        }}

        .eyebrow {{
            color: {COLORS["red"]};
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.16em;
            text-transform: uppercase;
            margin-bottom: 0.25rem;
        }}

        h1 {{
            color: {COLORS["text"]} !important;
            letter-spacing: -0.035em;
            font-size: 2.25rem !important;
            margin-bottom: 0.35rem !important;
        }}

        .page-subtitle {{
            color: {COLORS["muted"]};
            margin-top: 0;
            margin-bottom: 1.5rem;
        }}

        [data-testid="stMetric"] {{
            background: linear-gradient(145deg, {COLORS["panel"]}, {COLORS["panel_2"]});
            border: 1px solid {COLORS["border"]};
            border-radius: 16px;
            padding: 1.05rem 1.15rem;
            min-height: 118px;
            box-shadow: 0 16px 35px rgba(0, 0, 0, 0.16);
        }}

        [data-testid="stMetricLabel"] {{
            color: {COLORS["muted"]};
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }}

        [data-testid="stMetricValue"] {{
            color: {COLORS["text"]};
            font-size: 2rem;
            font-weight: 800;
        }}

        [data-testid="stMetricDelta"] {{
            color: #ff6b73;
        }}

        .panel {{
            background: rgba(21, 21, 26, 0.92);
            border: 1px solid {COLORS["border"]};
            border-radius: 16px;
            padding: 0.35rem;
            box-shadow: 0 16px 38px rgba(0, 0, 0, 0.17);
        }}

        .section-title {{
            color: {COLORS["text"]};
            font-size: 1.02rem;
            font-weight: 800;
            margin: 0.8rem 0 0.15rem 0.8rem;
        }}

        .section-note {{
            color: {COLORS["muted"]};
            font-size: 0.82rem;
            margin: 0 0 0.45rem 0.8rem;
        }}

        .status-pill {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            border: 1px solid {COLORS["border"]};
            background: {COLORS["panel"]};
            color: {COLORS["muted"]};
            border-radius: 999px;
            padding: 0.42rem 0.72rem;
            font-size: 0.78rem;
            margin-bottom: 1.1rem;
        }}

        .status-dot {{
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #22c55e;
            box-shadow: 0 0 12px rgba(34, 197, 94, 0.7);
        }}

        [data-testid="stSidebarNav"] {{
            display: none;
        }}

        [data-testid="stRadio"] label {{
            border-radius: 9px;
            padding: 0.42rem 0.55rem;
            color: {COLORS["muted"]};
        }}

        [data-testid="stRadio"] label:has(input:checked) {{
            background: rgba(229, 9, 20, 0.11);
            color: white;
        }}

        [data-testid="stDataFrame"] {{
            border: 1px solid {COLORS["border"]};
            border-radius: 12px;
            overflow: hidden;
        }}

        hr {{
            border-color: {COLORS["border"]};
        }}

        footer {{
            visibility: hidden;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_engine():
    return create_engine(
        URL.create(
            drivername="postgresql+psycopg2",
            username=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "streamlytics"),
        )
    )


@st.cache_data(ttl=300)
def load_data():
    project_root = Path(__file__).resolve().parent.parent

    try:
        engine = get_engine()
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
            df = pd.read_sql("SELECT * FROM netflix_titles", connection)
        return df, "PostgreSQL live"
    except Exception:
        csv_path = project_root / "data" / "processed" / "netflix_cleaned.csv"
        if csv_path.exists():
            return pd.read_csv(csv_path), "CSV fallback"
        return pd.DataFrame(), "No data source"


@st.cache_resource
def load_prediction_artifact():
    artifact_path = (
        Path(__file__).resolve().parent.parent
        / "models"
        / "content_type_classifier.joblib"
    )
    if not artifact_path.exists():
        return None
    return joblib.load(artifact_path)


df, source_status = load_data()


if df.empty:
    st.error("No data source is available. Start PostgreSQL or add the cleaned CSV.")
    st.stop()


def chart_layout(fig, title=None, height=370):
    fig.update_layout(
        title=title,
        height=height,
        margin=dict(l=20, r=20, t=25, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color=COLORS["text"]),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
        hoverlabel=dict(
            bgcolor=COLORS["panel_2"],
            bordercolor=COLORS["border"],
            font_color=COLORS["text"],
        ),
    )
    fig.update_xaxes(
        gridcolor="#292932",
        zeroline=False,
        tickfont=dict(color=COLORS["muted"]),
        title_font=dict(color=COLORS["muted"]),
    )
    fig.update_yaxes(
        gridcolor="#292932",
        zeroline=False,
        tickfont=dict(color=COLORS["muted"]),
        title_font=dict(color=COLORS["muted"]),
    )
    return fig


def panel_chart(fig):
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)


with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">N</div>'
        '<div class="brand-name">STREAMLYTICS</div></div>',
        unsafe_allow_html=True,
    )
    st.caption("NETFLIX CONTENT INTELLIGENCE")
    st.divider()

    section = st.radio(
        "Navigation",
        [
            "Overview",
            "Content Analysis",
            "Country Analysis",
            "Genre Analysis",
            "Duration Analysis",
            "Ratings Analysis",
            "Prediction",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("DATA SOURCE")
    st.markdown(
        f'<div class="status-pill"><span class="status-dot"></span>{source_status}</div>',
        unsafe_allow_html=True,
    )
    st.caption("Updated from the project dataset")


content_counts = df["type"].fillna("Unknown").value_counts()
total_titles = len(df)
total_movies = int(content_counts.get("Movie", 0))
total_tv = int(content_counts.get("TV Show", 0))

country_series = (
    df["country"]
    .fillna("Unknown")
    .astype(str)
    .str.split(",")
    .explode()
    .str.strip()
)
country_count = country_series[
    (country_series != "") & (country_series != "Unknown")
].nunique()


def kpi_row():
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Titles", f"{total_titles:,}")
    c2.metric("Movies", f"{total_movies:,}")
    c3.metric("TV Shows", f"{total_tv:,}")
    c4.metric("Countries", f"{country_count:,}")


if section != "Prediction":
    st.markdown(
        '<div class="eyebrow">Netflix analytics</div>',
        unsafe_allow_html=True,
    )
    st.title("Content Intelligence")
    st.markdown(
        '<p class="page-subtitle">A cinematic view of Netflix catalog performance, content mix, and audience-facing formats.</p>',
        unsafe_allow_html=True,
    )
    kpi_row()
    st.write("")


if section in ("Overview", "Content Analysis"):
    left, right = st.columns([0.9, 1.1])

    with left:
        pie = px.pie(
            content_counts.reset_index(name="titles").rename(columns={"index": "type"}),
            names="type",
            values="titles",
            hole=0.72,
            color="type",
            color_discrete_map={"Movie": COLORS["red"], "TV Show": "#7D7D8C"},
        )
        pie.update_traces(
            textposition="outside",
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>Titles: %{value:,}<br>Share: %{percent}<extra></extra>",
        )
        pie = chart_layout(pie, height=390)
        st.markdown('<div class="section-title">Catalog Mix</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-note">Share of movies and TV shows</div>', unsafe_allow_html=True)
        panel_chart(pie)

    with right:
        trend = (
            df.dropna(subset=["release_year"])
            .assign(release_year=lambda x: pd.to_numeric(x["release_year"], errors="coerce"))
            .dropna(subset=["release_year"])
            .groupby(["release_year", "type"])
            .size()
            .reset_index(name="titles")
        )
        line = px.area(
            trend,
            x="release_year",
            y="titles",
            color="type",
            color_discrete_map={"Movie": COLORS["red"], "TV Show": "#8B8BA1"},
            line_shape="spline",
            labels={"release_year": "Release Year", "titles": "Titles"},
        )
        line.update_traces(line=dict(width=3))
        line = chart_layout(line, height=390)
        st.markdown('<div class="section-title">Release Trend</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-note">Titles by original release year</div>', unsafe_allow_html=True)
        panel_chart(line)


if section in ("Overview", "Country Analysis"):
    country_data = (
        country_series[
            (country_series != "") & (country_series != "Unknown")
        ]
        .value_counts()
        .head(10)
        .sort_values()
        .reset_index(name="titles")
        .rename(columns={"index": "country"})
    )
    bar = px.bar(
        country_data,
        x="titles",
        y="country",
        orientation="h",
        text="titles",
        color_discrete_sequence=[COLORS["red"]],
        labels={"titles": "Titles", "country": "Country"},
    )
    bar.update_traces(
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Titles: %{x:,}<extra></extra>",
    )
    bar = chart_layout(bar, height=420)
    st.markdown('<div class="section-title">Leading Production Countries</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-note">Top 10 country-title associations</div>', unsafe_allow_html=True)
    panel_chart(bar)


if section in ("Overview", "Genre Analysis"):
    genre_series = (
        df["listed_in"]
        .fillna("")
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )
    genre_data = (
        genre_series[genre_series != ""]
        .value_counts()
        .head(10)
        .sort_values()
        .reset_index(name="titles")
        .rename(columns={"listed_in": "genre"})
    )
    bar = px.bar(
        genre_data,
        x="titles",
        y="genre",
        orientation="h",
        text="titles",
        color_discrete_sequence=["#F0444C"],
        labels={"titles": "Titles", "genre": "Genre"},
    )
    bar.update_traces(
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Titles: %{x:,}<extra></extra>",
    )
    bar = chart_layout(bar, height=420)
    st.markdown('<div class="section-title">Top Genres</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-note">Genres ranked by catalog associations</div>', unsafe_allow_html=True)
    panel_chart(bar)


if section in ("Overview", "Duration Analysis"):
    movies = df[df["type"].eq("Movie")].copy()
    tv = df[df["type"].eq("TV Show")].copy()
    movies["duration_minutes"] = pd.to_numeric(
        movies["duration"].astype(str).str.extract(r"(\d+)")[0],
        errors="coerce",
    )
    tv["seasons"] = pd.to_numeric(
        tv["duration"].astype(str).str.extract(r"(\d+)")[0],
        errors="coerce",
    )

    left, right = st.columns(2)
    with left:
        histogram = px.histogram(
            movies.dropna(subset=["duration_minutes"]),
            x="duration_minutes",
            nbins=30,
            color_discrete_sequence=[COLORS["red"]],
            labels={"duration_minutes": "Duration (minutes)", "count": "Movies"},
        )
        histogram.update_layout(bargap=0.08)
        histogram = chart_layout(histogram, height=390)
        st.markdown('<div class="section-title">Movie Duration</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-note">Runtime distribution</div>', unsafe_allow_html=True)
        panel_chart(histogram)

    with right:
        season_data = tv["seasons"].dropna().value_counts().sort_index().reset_index(name="titles")
        season_data.rename(columns={"index": "seasons"}, inplace=True)
        season = px.bar(
            season_data,
            x="seasons",
            y="titles",
            text="titles",
            color_discrete_sequence=["#A45A63"],
            labels={"seasons": "Number of Seasons", "titles": "TV Shows"},
        )
        season.update_traces(textposition="outside")
        season = chart_layout(season, height=390)
        st.markdown('<div class="section-title">TV Show Seasons</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-note">Catalog length distribution</div>', unsafe_allow_html=True)
        panel_chart(season)

    average_movie = movies["duration_minutes"].mean()
    median_movie = movies["duration_minutes"].median()
    mode_season = tv["seasons"].mode().iloc[0] if not tv["seasons"].dropna().empty else 0
    m1, m2, m3 = st.columns(3)
    m1.metric("Average Movie", f"{average_movie:.1f} min")
    m2.metric("Median Movie", f"{median_movie:.0f} min")
    m3.metric("Most Common", f"{int(mode_season)} season")


if section in ("Overview", "Ratings Analysis"):
    rating_data = (
        df["rating"]
        .fillna("Unknown")
        .astype(str)
        .loc[lambda s: s != "Unknown"]
        .value_counts()
        .reset_index(name="titles")
        .rename(columns={"index": "rating"})
    )
    ratings = px.bar(
        rating_data,
        x="rating",
        y="titles",
        text="titles",
        color="titles",
        color_continuous_scale=["#4A3033", COLORS["red"]],
        labels={"rating": "Content Rating", "titles": "Titles"},
    )
    ratings.update_traces(textposition="outside")
    ratings.update_coloraxes(showscale=False)
    ratings = chart_layout(ratings, height=390)
    st.markdown('<div class="section-title">Content Ratings</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-note">Titles grouped by maturity rating</div>', unsafe_allow_html=True)
    panel_chart(ratings)


if section == "Prediction":
    st.markdown(
        '<div class="eyebrow">Machine learning</div>',
        unsafe_allow_html=True,
    )
    st.title("Content Type Prediction")
    st.markdown(
        '<p class="page-subtitle">Estimate whether a catalog entry is a Movie or TV Show using release year, maturity rating, and country metadata.</p>',
        unsafe_allow_html=True,
    )
    st.info(
        "This model predicts catalog format only. It does not estimate popularity, "
        "viewership, quality, or commercial performance."
    )

    artifact = load_prediction_artifact()
    if artifact is None:
        st.warning(
            "The trained prediction model is not available yet. Run all cells in "
            "`notebooks/04_machine_learning_and_prediction.ipynb` to compare models "
            "and create `models/content_type_classifier.joblib`."
        )
    else:
        left, right = st.columns([1.1, 0.9])
        with left:
            with st.form("content_type_prediction"):
                release_year = st.number_input(
                    "Release year",
                    min_value=1925,
                    max_value=2035,
                    value=2020,
                    step=1,
                )
                known_ratings = sorted(
                    rating
                    for rating in df["rating"].dropna().astype(str).unique()
                    if rating and rating != "Unknown"
                )
                rating_options = ["Unknown", *known_ratings]
                rating = st.selectbox("Maturity rating", rating_options)

                known_countries = sorted(
                    country
                    for country in country_series.unique()
                    if country and country != "Unknown"
                )
                country_selection = st.multiselect(
                    "Production country or countries",
                    known_countries,
                    default=["United States"]
                    if "United States" in known_countries
                    else [],
                    help="Select one or more countries, or leave empty if unknown.",
                )
                submitted = st.form_submit_button(
                    "Predict content type",
                    type="primary",
                    use_container_width=True,
                )

        with right:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            st.markdown(
                '<div class="section-title">Model details</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f"**Selected model:** {artifact['selected_model']}  \n"
                f"**Selection metric:** validation macro-F1  \n"
                f"**Inputs:** release year, rating, and country",
            )
            test_metrics = artifact.get("test_metrics", {})
            if test_metrics:
                st.metric(
                    "Held-out test macro-F1",
                    f"{test_metrics.get('macro_f1', 0):.3f}",
                )
                st.metric(
                    "Held-out test balanced accuracy",
                    f"{test_metrics.get('balanced_accuracy', 0):.3f}",
                )
            st.markdown("</div>", unsafe_allow_html=True)

        if submitted:
            country_input = ", ".join(country_selection) or "Unknown"
            sample = prediction_frame(
                int(release_year),
                rating,
                country_input,
            )
            model = artifact["model"]
            prediction = model.predict(sample)[0]
            st.success(f"Predicted catalog type: **{prediction}**")
            if hasattr(model, "predict_proba"):
                probabilities = model.predict_proba(sample)[0]
                probability_by_class = dict(
                    zip(model.classes_, probabilities, strict=True)
                )
                probability_columns = st.columns(len(probability_by_class))
                for column, (label, probability) in zip(
                    probability_columns,
                    probability_by_class.items(),
                    strict=True,
                ):
                    column.metric(label, f"{probability:.1%}")
            else:
                st.caption(
                    "This selected model does not provide calibrated class probabilities."
                )


st.markdown("<br>", unsafe_allow_html=True)
st.caption("STREAMLYTICS  /  NETFLIX DATA ANALYTICS  /  2008-2021")
