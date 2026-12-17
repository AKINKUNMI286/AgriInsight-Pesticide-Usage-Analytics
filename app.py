
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AgriInsight | Global Pesticide Analytics",
    page_icon="🌍",
    layout="wide"
)


# =====================================================
# 2. CUSTOM STYLING
# =====================================================

st.markdown("""
<style>
.main {
    background-color: #f8faf9;
}

h1, h2, h3 {
    color: #174d32;
}

[data-testid="stMetric"] {
    background-color: #ffffff;
    padding: 18px;
    border-radius: 10px;
    border: 1px solid #e1e9e3;
}

.stDownloadButton button {
    background-color: #176b3a;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. PROJECT HEADER
# =====================================================

st.title("🌍 AgriInsight")
st.subheader("Global Pesticide Usage Analytics")

st.markdown("""
Explore pesticide usage across countries and areas between
1990 and 2016. This dashboard provides insights into global
usage patterns, historical trends and country-level comparisons.
""")

st.divider()


# =====================================================
# 4. LOAD DATASETS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "pesticides_cleaned.csv"
SUMMARY_FILE = BASE_DIR / "final_analytical_dataset.csv"


@st.cache_data
def load_data():

    detail = pd.read_csv(DATA_FILE)
    summary = pd.read_csv(SUMMARY_FILE)

    detail["Year"] = pd.to_numeric(
        detail["Year"], errors="coerce"
    )

    detail["Value"] = pd.to_numeric(
        detail["Value"], errors="coerce"
    )

    detail = detail.dropna(
        subset=["Area", "Year", "Value"]
    )

    detail["Area"] = detail["Area"].astype(str)

    return detail, summary


try:
    df, summary_df = load_data()

except FileNotFoundError as error:
    st.error(
        "A required dataset could not be found. "
        "Make sure both CSV files are in the same folder as app.py."
    )
    st.code(str(error))
    st.stop()

except Exception as error:
    st.error("There was a problem loading the datasets.")
    st.code(str(error))
    st.stop()


required_columns = ["Area", "Year", "Value"]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        f"The cleaned dataset is missing these columns: {missing_columns}"
    )
    st.stop()

if df.empty:
    st.error("The cleaned dataset contains no usable records.")
    st.stop()


# =====================================================
# 5. SIDEBAR FILTERS
# =====================================================

st.sidebar.title("🎛️ Dashboard Filters")

st.sidebar.write(
    "Use these filters to explore pesticide usage."
)

min_year = int(df["Year"].min())
max_year = int(df["Year"].max())

selected_years = st.sidebar.slider(
    "Select Year Range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year),
    step=1
)

all_countries = sorted(
    df["Area"].dropna().unique().tolist()
)

selected_countries = st.sidebar.multiselect(
    "Select Countries / Areas",
    options=all_countries,
    default=all_countries
)


# =====================================================
# 6. FILTER DATA
# =====================================================

filtered_df = df[
    (df["Year"] >= selected_years[0]) &
    (df["Year"] <= selected_years[1])
].copy()

if selected_countries:
    filtered_df = filtered_df[
        filtered_df["Area"].isin(selected_countries)
    ].copy()

if filtered_df.empty:
    st.warning(
        "No records match your selected filters. "
        "Please change the year range or country selection."
    )
    st.stop()


# =====================================================
# 7. SUMMARY CALCULATIONS
# =====================================================

country_usage = (
    filtered_df.groupby("Area", as_index=False)["Value"]
    .sum()
    .sort_values("Value", ascending=False)
)

yearly_usage = (
    filtered_df.groupby("Year", as_index=False)["Value"]
    .sum()
    .sort_values("Year")
)

total_usage = filtered_df["Value"].sum()

number_of_countries = filtered_df["Area"].nunique()

number_of_years = filtered_df["Year"].nunique()

average_usage = filtered_df["Value"].mean()


# =====================================================
# 8. KEY PERFORMANCE INDICATORS
# =====================================================

st.subheader("📊 Global Usage Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Recorded Usage",
    f"{total_usage:,.0f} tonnes"
)

col2.metric(
    "Countries / Areas",
    f"{number_of_countries:,}"
)

col3.metric(
    "Years Covered",
    f"{number_of_years:,}"
)

col4.metric(
    "Average Usage",
    f"{average_usage:,.0f} tonnes"
)

st.divider()


# =====================================================
# 9. GLOBAL PESTICIDE USAGE MAP
# =====================================================

st.subheader("🗺️ Global Pesticide Usage Map")

st.write(
    "Explore recorded pesticide usage across countries. "
    "The red star identifies Nigeria, for which the original "
    "dataset contains no pesticide usage records."
)

map_data = country_usage.copy()

map_fig = px.choropleth(
    map_data,
    locations="Area",
    locationmode="country names",
    color="Value",
    hover_name="Area",
    color_continuous_scale="Greens",
    title="Total Recorded Pesticide Usage by Country",
    labels={
        "Value": "Usage (tonnes)"
    }
)

# Add a prominent Nigeria marker.
# This is a geographical marker, not a usage measurement.

map_fig.add_trace(
    go.Scattergeo(
        lon=[8.6753],
        lat=[9.0820],
        mode="markers+text",
        marker=dict(
            size=18,
            color="red",
            symbol="star",
            line=dict(
                width=2,
                color="white"
            )
        ),
        text=["NIGERIA - NO DATA"],
        textposition="top right",
        textfont=dict(
            size=14,
            color="red"
        ),
        name="Nigeria - No Data Available",
        showlegend=True,
        hovertemplate=(
            "<b>NIGERIA</b><br>"
            "Pesticide usage: No data available"
            "<extra></extra>"
        )
    )
)

map_fig.update_geos(
    scope="world",
    showland=True,
    landcolor="lightgrey",
    showcountries=True,
    countrycolor="white",
    projection_type="natural earth"
)

map_fig.update_layout(
    height=650,
    margin=dict(l=0, r=0, t=50, b=0),
    legend_title_text="Map Information"
)

st.plotly_chart(
    map_fig,
    width="stretch"
)

st.caption(
    "The red star identifies Nigeria. Nigeria has no pesticide "
    "usage records in the original dataset. No usage figure "
    "has been invented."
)

st.divider()


# =====================================================
# 10. TOP 10 COUNTRIES / AREAS
# =====================================================

st.subheader("🏆 Top 10 Countries / Areas by Usage")

top_countries = country_usage.head(10)

top_fig = px.bar(
    top_countries.sort_values("Value"),
    x="Value",
    y="Area",
    orientation="h",
    color="Value",
    color_continuous_scale="Greens",
    title="Top 10 Countries / Areas",
    labels={
        "Value": "Usage (tonnes)",
        "Area": "Country / Area"
    }
)

top_fig.update_layout(
    height=500,
    showlegend=False
)

st.plotly_chart(
    top_fig,
    width="stretch"
)

st.divider()


# =====================================================
# 11. HISTORICAL USAGE TRENDS
# =====================================================

st.subheader("📈 Historical Pesticide Usage Trends")

trend_fig = px.line(
    yearly_usage,
    x="Year",
    y="Value",
    markers=True,
    title="Pesticide Usage Over Time",
    labels={
        "Year": "Year",
        "Value": "Usage (tonnes)"
    }
)

trend_fig.update_layout(
    height=450
)

st.plotly_chart(
    trend_fig,
    width="stretch"
)

st.divider()


# =====================================================
# 12. COUNTRY COMPARISON
# =====================================================

st.subheader("🌎 Country Comparison")

comparison_countries = st.multiselect(
    "Choose countries / areas to compare",
    options=all_countries,
    default=all_countries[:3],
    key="comparison_countries"
)

if comparison_countries:

    comparison_df = filtered_df[
        filtered_df["Area"].isin(comparison_countries)
    ]

    comparison_summary = (
        comparison_df.groupby("Area", as_index=False)["Value"]
        .sum()
        .sort_values("Value", ascending=False)
    )

    comparison_fig = px.bar(
        comparison_summary,
        x="Area",
        y="Value",
        color="Area",
        title="Pesticide Usage Comparison",
        labels={
            "Area": "Country / Area",
            "Value": "Usage (tonnes)"
        }
    )

    comparison_fig.update_layout(
        height=450,
        showlegend=False
    )

    st.plotly_chart(
        comparison_fig,
        width="stretch"
    )

else:
    st.info(
        "Select at least one country or area to compare."
    )

st.divider()


# =====================================================
# 13. COUNTRY STATISTICS
# =====================================================

st.subheader("📋 Country / Area Statistics")

statistics = (
    filtered_df.groupby("Area")["Value"]
    .agg(
        Total_Usage="sum",
        Average_Usage="mean",
        Minimum_Usage="min",
        Maximum_Usage="max",
        Number_of_Records="count"
    )
    .reset_index()
    .sort_values("Total_Usage", ascending=False)
)

statistics_display = statistics.copy()

numeric_columns = [
    "Total_Usage",
    "Average_Usage",
    "Minimum_Usage",
    "Maximum_Usage"
]

for column in numeric_columns:
    statistics_display[column] = (
        statistics_display[column].round(2)
    )

st.dataframe(
    statistics_display,
    width="stretch",
    hide_index=True
)

st.divider()


# =====================================================
# 14. DATA EXPLORER
# =====================================================

st.subheader("🔎 Explore the Detailed Dataset")

st.write(
    "Explore individual pesticide usage records "
    "included in the selected filters."
)

st.dataframe(
    filtered_df,
    width="stretch",
    hide_index=True
)

st.caption(
    f"Displaying {len(filtered_df):,} records."
)

st.divider()


# =====================================================
# 15. DOWNLOAD REPORTS
# =====================================================

st.subheader("📥 Download Reports")

download_col1, download_col2 = st.columns(2)

with download_col1:

    country_csv = statistics.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Country Statistics",
        data=country_csv,
        file_name="agriinsight_country_statistics.csv",
        mime="text/csv"
    )

with download_col2:

    detailed_csv = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Detailed Dataset",
        data=detailed_csv,
        file_name="agriinsight_detailed_data.csv",
        mime="text/csv"
    )

st.divider()


# =====================================================
# 16. PROJECT INFORMATION
# =====================================================

st.subheader("ℹ️ About AgriInsight")

st.markdown("""
**AgriInsight – Global Pesticide Usage Analytics** is a
data analytics project designed to explore pesticide usage
patterns across countries and areas.

### Project objectives

- Explore global pesticide usage.
- Identify countries / areas with higher recorded usage.
- Examine historical pesticide usage trends.
- Compare pesticide usage between countries.
- Present findings through interactive visualisations.

### Dataset information

- Coverage: 1990–2016.
- Measurement: Tonnes of active ingredients.
- Nigeria: Not included in the original dataset.

### Data limitation

Nigeria is marked on the geographical map for reference.
The red star does not represent a pesticide usage measurement.
""")

st.caption(
    "AgriInsight | Global Pesticide Usage Analytics"
)
