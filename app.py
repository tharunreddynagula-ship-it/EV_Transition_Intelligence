from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="EV Transition Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parent

DATA_FILE = ROOT / "DATA" / "PROCESSED" / "final_modelling_dataset.csv"
ENERGY_FILE = ROOT / "DATA" / "PROCESSED" / "energy_indicators.csv"
PREDICTIONS_FILE = ROOT / "DATA" / "PROCESSED" / "all_model_predictions.csv"


# =========================================================
# 2. DATA LOADING
# =========================================================

@st.cache_data
def load_main_data():
    data = pd.read_csv(DATA_FILE)

    required = [
        "country",
        "year",
        "ev_sales_share",
        "gdp_per_capita",
        "population",
    ]

    missing = [col for col in required if col not in data.columns]

    if missing:
        raise ValueError(
            f"Main dataset is missing these columns: {missing}"
        )

    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data["ev_sales_share"] = pd.to_numeric(
        data["ev_sales_share"], errors="coerce"
    )
    data["gdp_per_capita"] = pd.to_numeric(
        data["gdp_per_capita"], errors="coerce"
    )
    data["population"] = pd.to_numeric(
        data["population"], errors="coerce"
    )

    data = data.dropna(subset=["country", "year", "ev_sales_share"])
    data["year"] = data["year"].astype(int)

    return data


@st.cache_data
def load_energy_data():
    if not ENERGY_FILE.exists():
        return pd.DataFrame()

    data = pd.read_csv(ENERGY_FILE)

    required = [
        "region",
        "indicator",
        "mode",
        "powertrain",
        "year",
        "unit",
        "value",
    ]

    missing = [col for col in required if col not in data.columns]

    if missing:
        raise ValueError(
            f"Energy dataset is missing these columns: {missing}"
        )

    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data["value"] = pd.to_numeric(data["value"], errors="coerce")

    return data.dropna(subset=["year", "value"])


@st.cache_data
def load_predictions():
    if not PREDICTIONS_FILE.exists():
        return pd.DataFrame()

    return pd.read_csv(PREDICTIONS_FILE)


try:
    df = load_main_data()
    energy = load_energy_data()
    predictions = load_predictions()

except Exception as error:
    st.error(f"Could not load dashboard data: {error}")
    st.stop()


# =========================================================
# 3. GENERAL HELPERS
# =========================================================

YEARS = sorted(df["year"].unique())
LATEST_YEAR = int(max(YEARS))


def format_number(value):
    if pd.isna(value):
        return "Unavailable"

    return f"{value:,.0f}"


def format_percentage(value):
    if pd.isna(value):
        return "Unavailable"

    return f"{value:.2f}%"


def country_name_for_energy(country):
    """
    Match country names between the modelling dataset
    and the IEA energy dataset where possible.
    """
    mapping = {
        "United States": "USA",
        "United States of America": "USA",
        "Korea, Rep.": "Korea",
        "Republic of Korea": "Korea",
        "Russian Federation": "Russia",
        "Türkiye": "Turkiye",
    }

    return mapping.get(country, country)


def show_source(text):
    st.caption(f"Source: {text}")


def find_column(data, candidates):
    """
    Find the first matching column from a list of possible names.
    """
    for column in candidates:
        if column in data.columns:
            return column

    return None


# =========================================================
# 4. SIDEBAR NAVIGATION
# =========================================================

st.sidebar.title("⚡ EV Intelligence")
st.sidebar.caption("Global Electric Mobility Analysis")

page = st.sidebar.radio(
    "Navigation",
    [
        "Global Overview",
        "Country Comparison",
        "Adoption Drivers",
        "ML Predictions",
        "Energy & Infrastructure",
        "Country Intelligence",
    ],
)

st.sidebar.divider()

st.sidebar.markdown("**Project information**")
st.sidebar.caption("Data sources: IEA and World Bank")
st.sidebar.caption("Project: EV Transition Intelligence")
st.sidebar.caption(f"Latest year: {LATEST_YEAR}")


# =========================================================
# 5. GLOBAL OVERVIEW
# =========================================================

if page == "Global Overview":

    st.title("Global EV Transition Overview")

    st.markdown(
        """
        Explore electric vehicle adoption across countries,
        economic indicators and the global transition towards
        electric mobility.
        """
    )

    latest_data = df[df["year"] == LATEST_YEAR].copy()

    country_count = latest_data["country"].nunique()
    average_share = latest_data["ev_sales_share"].mean()
    median_share = latest_data["ev_sales_share"].median()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Countries with Data",
        country_count,
    )

    col2.metric(
        "Average EV Sales Share",
        format_percentage(average_share),
    )

    col3.metric(
        "Median EV Sales Share",
        format_percentage(median_share),
    )

    col4.metric(
        "Latest Data Year",
        LATEST_YEAR,
    )

    st.divider()

    # Average adoption trend
    st.subheader("Global EV Adoption Trend")

    yearly = (
        df.groupby("year")
        .agg(
            average_share=("ev_sales_share", "mean"),
            median_share=("ev_sales_share", "median"),
            countries=("country", "nunique"),
        )
        .reset_index()
    )

    fig = px.line(
        yearly,
        x="year",
        y="average_share",
        markers=True,
        title="Average Country EV Sales Share Over Time",
        labels={
            "year": "Year",
            "average_share": "Average EV Sales Share (%)",
        },
    )

    fig.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "The yearly average is calculated across available "
        "country observations. Country coverage varies by year."
    )

    st.divider()

    # Top countries
    st.subheader(f"Leading EV Markets — {LATEST_YEAR}")

    top_countries = (
        latest_data[
            ["country", "ev_sales_share"]
        ]
        .sort_values("ev_sales_share", ascending=False)
        .head(10)
    )

    fig_top = px.bar(
        top_countries.sort_values("ev_sales_share"),
        x="ev_sales_share",
        y="country",
        orientation="h",
        title=f"Top 10 Countries by EV Sales Share — {LATEST_YEAR}",
        labels={
            "country": "Country",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_top.update_layout(template="plotly_white")

    st.plotly_chart(fig_top, use_container_width=True)

    st.divider()

    # Country coverage
    st.subheader("Data Coverage")

    coverage = (
        df.groupby("year")["country"]
        .nunique()
        .reset_index(name="countries")
    )

    fig_coverage = px.bar(
        coverage,
        x="year",
        y="countries",
        title="Number of Countries with Available EV Data",
        labels={
            "year": "Year",
            "countries": "Number of Countries",
        },
    )

    fig_coverage.update_layout(template="plotly_white")

    st.plotly_chart(fig_coverage, use_container_width=True)

    show_source("IEA Global EV Data Explorer and World Bank.")


# =========================================================
# 6. COUNTRY COMPARISON
# =========================================================

elif page == "Country Comparison":

    st.title("Country Comparison")

    st.markdown(
        "Compare EV adoption and economic indicators across "
        "selected countries."
    )

    countries = sorted(df["country"].unique())

    default_countries = [
        country
        for country in ["Germany", "China", "USA"]
        if country in countries
    ]

    selected_countries = st.multiselect(
        "Select countries to compare",
        options=countries,
        default=default_countries,
    )

    selected_year = st.slider(
        "Select year",
        min_value=int(min(YEARS)),
        max_value=int(max(YEARS)),
        value=LATEST_YEAR,
    )

    if not selected_countries:

        st.warning("Please select at least one country.")

    else:

        comparison = df[
            (df["country"].isin(selected_countries))
            & (df["year"] == selected_year)
        ].copy()

        if comparison.empty:

            st.warning(
                "No observations are available for this selection."
            )

        else:

            st.subheader(f"Country Indicators — {selected_year}")

            col1, col2 = st.columns(2)

            with col1:

                fig_ev = px.bar(
                    comparison.sort_values(
                        "ev_sales_share",
                        ascending=False,
                    ),
                    x="country",
                    y="ev_sales_share",
                    color="country",
                    title="EV Sales Share (%)",
                    labels={
                        "country": "Country",
                        "ev_sales_share": "EV Sales Share (%)",
                    },
                )

                fig_ev.update_layout(
                    template="plotly_white",
                    showlegend=False,
                )

                st.plotly_chart(
                    fig_ev,
                    use_container_width=True,
                )

            with col2:

                fig_gdp = px.bar(
                    comparison.sort_values(
                        "gdp_per_capita",
                        ascending=False,
                    ),
                    x="country",
                    y="gdp_per_capita",
                    color="country",
                    title="GDP Per Capita",
                    labels={
                        "country": "Country",
                        "gdp_per_capita": "GDP Per Capita (US$)",
                    },
                )

                fig_gdp.update_layout(
                    template="plotly_white",
                    showlegend=False,
                )

                st.plotly_chart(
                    fig_gdp,
                    use_container_width=True,
                )

            st.divider()

            st.subheader("Historical EV Adoption Comparison")

            historical = df[
                df["country"].isin(selected_countries)
            ].copy()

            fig_trend = px.line(
                historical,
                x="year",
                y="ev_sales_share",
                color="country",
                markers=True,
                title="EV Sales Share by Country Over Time",
                labels={
                    "year": "Year",
                    "ev_sales_share": "EV Sales Share (%)",
                    "country": "Country",
                },
            )

            fig_trend.update_layout(
                template="plotly_white",
                hovermode="x unified",
            )

            st.plotly_chart(
                fig_trend,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Country Data Table")

            display_columns = [
                "country",
                "year",
                "ev_sales_share",
                "gdp_per_capita",
                "population",
            ]

            st.dataframe(
                comparison[display_columns],
                use_container_width=True,
                hide_index=True,
            )

            show_source("IEA Global EV Data Explorer and World Bank.")


# =========================================================
# 7. ADOPTION DRIVERS
# =========================================================

elif page == "Adoption Drivers":

    st.title("EV Adoption Drivers")

    st.markdown(
        """
        Explore how economic conditions and population relate
        to electric vehicle adoption across countries.
        """
    )

    driver_year = st.slider(
        "Select year",
        min_value=int(min(YEARS)),
        max_value=LATEST_YEAR,
        value=LATEST_YEAR,
        key="driver_year",
    )

    driver_data = df[df["year"] == driver_year].copy()

    st.subheader(f"Adoption Drivers — {driver_year}")

    col1, col2 = st.columns(2)

    with col1:

        gdp_data = driver_data.dropna(
            subset=["gdp_per_capita", "ev_sales_share"]
        )

        fig_gdp = px.scatter(
            gdp_data,
            x="gdp_per_capita",
            y="ev_sales_share",
            hover_name="country",
            size="population",
            title="GDP Per Capita and EV Sales Share",
            labels={
                "gdp_per_capita": "GDP Per Capita (US$)",
                "ev_sales_share": "EV Sales Share (%)",
                "population": "Population",
            },
        )

        fig_gdp.update_layout(template="plotly_white")

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        population_data = driver_data.dropna(
            subset=["population", "ev_sales_share"]
        )

        fig_population = px.scatter(
            population_data,
            x="population",
            y="ev_sales_share",
            hover_name="country",
            title="Population and EV Sales Share",
            labels={
                "population": "Population",
                "ev_sales_share": "EV Sales Share (%)",
            },
        )

        fig_population.update_layout(template="plotly_white")

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    st.subheader("Economic Indicators Over Time")

    selected_driver_countries = st.multiselect(
        "Select countries",
        options=sorted(df["country"].unique()),
        default=[
            c for c in ["Germany", "China", "USA"]
            if c in df["country"].unique()
        ],
        key="driver_countries",
    )

    if selected_driver_countries:

        driver_history = df[
            df["country"].isin(selected_driver_countries)
        ].copy()

        fig_history = px.line(
            driver_history,
            x="year",
            y="gdp_per_capita",
            color="country",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
                "country": "Country",
            },
        )

        fig_history.update_layout(template="plotly_white")

        st.plotly_chart(
            fig_history,
            use_container_width=True,
        )

    st.divider()

    st.subheader("Correlation Analysis")

    correlation_columns = [
        "ev_sales_share",
        "gdp_per_capita",
        "population",
    ]

    correlation = driver_data[
        correlation_columns
    ].corr(method="pearson")

    fig_corr = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Correlation Between EV Adoption and Economic Indicators",
    )

    st.plotly_chart(
        fig_corr,
        use_container_width=True,
    )

    st.info(
        "Correlation indicates statistical association, not causation. "
        "Economic indicators alone do not explain all differences "
        "in EV adoption."
    )

    show_source("IEA Global EV Data Explorer and World Bank.")



# =========================================================
# 8. MACHINE LEARNING PREDICTIONS
# =========================================================

elif page == "ML Predictions":

    st.title("Machine Learning Predictions")

    st.markdown(
        """
        Compare the forecasting approaches used to predict
        EV sales share across countries.
        """
    )

    if predictions.empty:

        st.warning(
            "The model prediction file was not found or contains no data."
        )

    else:

        required_columns = [
            "country",
            "year",
            "ev_sales_share",
            "prediction",
            "dataset_split",
            "model",
        ]

        missing_columns = [
            col for col in required_columns
            if col not in predictions.columns
        ]

        if missing_columns:

            st.error(
                f"Prediction dataset is missing columns: {missing_columns}"
            )

        else:

            model_data = predictions.copy()

            model_data["year"] = pd.to_numeric(
                model_data["year"], errors="coerce"
            )

            model_data["ev_sales_share"] = pd.to_numeric(
                model_data["ev_sales_share"], errors="coerce"
            )

            model_data["prediction"] = pd.to_numeric(
                model_data["prediction"], errors="coerce"
            )

            model_data = model_data.dropna(
                subset=[
                    "year",
                    "ev_sales_share",
                    "prediction",
                    "model",
                    "dataset_split",
                    "country",
                ]
            )

            model_data["year"] = model_data["year"].astype(int)

            # Error is prediction minus actual.
            model_data["error"] = (
                model_data["prediction"]
                - model_data["ev_sales_share"]
            )

            model_data["absolute_error"] = (
                model_data["error"].abs()
            )

            model_data["squared_error"] = (
                model_data["error"] ** 2
            )

            # Separate validation and held-out test records.
            validation_data = model_data[
                model_data["dataset_split"] == "validation"
            ].copy()

            test_data = model_data[
                model_data["dataset_split"] == "test"
            ].copy()

            if test_data.empty:

                st.error("No held-out test observations were found.")

            else:

                # -------------------------------------------------
                # FINAL TEST PERFORMANCE
                # -------------------------------------------------

                st.subheader("Final Model Evaluation — Test Data")

                test_metrics = (
                    test_data.groupby("model")
                    .agg(
                        observations=("error", "count"),
                        MAE=("absolute_error", "mean"),
                        MSE=("squared_error", "mean"),
                        Mean_Error=("error", "mean"),
                    )
                    .reset_index()
                )

                test_metrics["RMSE"] = (
                    test_metrics["MSE"] ** 0.5
                )

                test_metrics = test_metrics.drop(
                    columns=["MSE"]
                )

                test_metrics = test_metrics.sort_values(
                    "MAE"
                )

                best_model = test_metrics.iloc[0]["model"]

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Best Test Model",
                    str(best_model)
                )

                col2.metric(
                    "Best Test MAE",
                    f"{test_metrics.iloc[0]['MAE']:.4f}"
                )

                col3.metric(
                    "Test Observations",
                    int(test_metrics.iloc[0]["observations"])
                )

                st.dataframe(
                    test_metrics.round(4),
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "MAE and RMSE are measured in EV sales share "
                    "percentage points. Lower values indicate better "
                    "prediction accuracy."
                )

                st.info(
                    "The Persistence Baseline achieved the lowest "
                    "test MAE and RMSE. The machine-learning models "
                    "did not outperform this baseline on the held-out "
                    "test period."
                )

                st.caption(
                    "Mean error = prediction minus actual. "
                    "Positive values indicate overprediction; "
                    "negative values indicate underprediction."
                )

                # -------------------------------------------------
                # VALIDATION PERFORMANCE
                # -------------------------------------------------

                st.divider()

                st.subheader("Validation Performance")

                if not validation_data.empty:

                    validation_metrics = (
                        validation_data.groupby("model")
                        .agg(
                            observations=("error", "count"),
                            MAE=("absolute_error", "mean"),
                            MSE=("squared_error", "mean"),
                        )
                        .reset_index()
                    )

                    validation_metrics["RMSE"] = (
                        validation_metrics["MSE"] ** 0.5
                    )

                    validation_metrics = validation_metrics.drop(
                        columns=["MSE"]
                    )

                    st.dataframe(
                        validation_metrics.round(4),
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.warning(
                        "No validation observations are available."
                    )

                # -------------------------------------------------
                # TEST MAE COMPARISON CHART
                # -------------------------------------------------

                st.divider()

                st.subheader("Test Model Comparison")

                fig_metrics = px.bar(
                    test_metrics.sort_values("MAE"),
                    x="model",
                    y="MAE",
                    color="model",
                    text="MAE",
                    title="Test MAE by Model",
                    labels={
                        "model": "Model",
                        "MAE": "Mean Absolute Error",
                    }
                )

                fig_metrics.update_traces(
                    texttemplate="%{text:.2f}",
                    textposition="outside"
                )

                fig_metrics.update_layout(
                    template="plotly_white",
                    showlegend=False
                )

                st.plotly_chart(
                    fig_metrics,
                    use_container_width=True
                )

                # -------------------------------------------------
                # ACTUAL VS PREDICTED
                # -------------------------------------------------

                st.divider()

                st.subheader("Actual vs Predicted — Test Period")

                available_models = sorted(
                    test_data["model"].unique()
                )

                selected_model = st.selectbox(
                    "Select model",
                    available_models
                )

                selected_model_data = test_data[
                    test_data["model"] == selected_model
                ].copy()

                available_countries = sorted(
                    selected_model_data["country"].unique()
                )

                selected_country = st.selectbox(
                    "Select country",
                    available_countries
                )

                country_predictions = selected_model_data[
                    selected_model_data["country"] == selected_country
                ].sort_values("year")

                fig_prediction = go.Figure()

                fig_prediction.add_trace(
                    go.Scatter(
                        x=country_predictions["year"],
                        y=country_predictions["ev_sales_share"],
                        mode="lines+markers",
                        name="Actual"
                    )
                )

                fig_prediction.add_trace(
                    go.Scatter(
                        x=country_predictions["year"],
                        y=country_predictions["prediction"],
                        mode="lines+markers",
                        name="Predicted"
                    )
                )

                fig_prediction.update_layout(
                    title=(
                        f"{selected_country}: Actual vs Predicted "
                        f"({selected_model})"
                    ),
                    xaxis_title="Year",
                    yaxis_title="EV Sales Share (%)",
                    template="plotly_white",
                    hovermode="x unified"
                )

                # Display whole years only on the horizontal axis.
                fig_prediction.update_xaxes(
                    tickmode="linear",
                    dtick=1
                )

                st.plotly_chart(
                    fig_prediction,
                    use_container_width=True
                )

                # -------------------------------------------------
                # TEST PREDICTION RECORDS
                # -------------------------------------------------

                st.divider()

                st.subheader("Test Prediction Records")

                st.dataframe(
                    test_data[
                        [
                            "country",
                            "year",
                            "ev_sales_share",
                            "prediction",
                            "model",
                            "error",
                            "absolute_error",
                        ]
                    ].sort_values(
                        ["model", "country", "year"]
                    ),
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Source: Project modelling outputs. "
                    "Test period: 2023–2025."
                )

    st.info(
        "The project uses chronological training, validation and "
        "test periods. Predictions are rolling one-year-ahead "
        "estimates using the previous year's observed EV sales share. "
        "They are not recursive multi-year forecasts."
    )




# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")

# =========================================================
# 9. ENERGY AND INFRASTRUCTURE
# =========================================================

elif page == "Energy & Infrastructure":

    st.title("Energy & Infrastructure")

    st.markdown(
        """
        Explore EV charging infrastructure, electricity demand,
        battery deployment and estimated oil displacement across
        selected IEA regions and aggregates.
        """
    )

    st.caption(
        "Coverage is limited to nine IEA regions and aggregates: "
        "China, Europe, India, Japan, Korea, Latin America, "
        "Southeast Asia, USA and World. Data are not available "
        "for all countries in the modelling dataset."
    )

    if energy.empty:

        st.warning("The energy indicators dataset is unavailable.")

    else:

        indicators = sorted(
            energy["indicator"].dropna().unique()
        )

        selected_indicator = st.selectbox(
            "Select indicator",
            indicators,
        )

        indicator_data = energy[
            energy["indicator"] == selected_indicator
        ].copy()

        regions = sorted(
            indicator_data["region"].dropna().unique()
        )

        if not regions:

            st.warning(
                "No regional data are available for this indicator."
            )

        else:

            default_region = (
                "World" if "World" in regions else regions[0]
            )

            selected_region = st.selectbox(
                "Select IEA region or aggregate",
                regions,
                index=regions.index(default_region),
            )

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country. Germany is represented within the Europe "
                "aggregate where regional data are available."
            )

            region_data = indicator_data[
                indicator_data["region"] == selected_region
            ].copy()

            st.subheader(
                f"{selected_indicator} — {selected_region}"
            )

            # -------------------------------------------------
            # CHARGING POINTS
            # -------------------------------------------------

            if selected_indicator == "EV charging points":

                st.caption(
                    "Charging-point data availability varies by "
                    "country, category and year. Missing observations "
                    "are not treated as zero. Categories are displayed "
                    "separately to avoid misleading comparisons."
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="powertrain",
                    markers=True,
                    title="Public EV Charging Points Over Time",
                    labels={
                        "year": "Year",
                        "value": "Number of Charging Points",
                        "powertrain": "Charging Category",
                    },
                )

                y_axis_label = "Number of Charging Points"

            # -------------------------------------------------
            # OTHER ENERGY INDICATORS
            # -------------------------------------------------

            else:

                unit_labels = {
                    "Battery deployment": "Battery deployment (GWh)",
                    "Electricity demand": "Electricity demand (GWh)",
                    "Oil displacement Mlge":
                        "Million litres of gasoline equivalent (Mlge)",
                    "Oil displacement, Mbd":
                        "Million barrels per day (Mbd)",
                }

                y_axis_label = unit_labels.get(
                    selected_indicator,
                    str(region_data["unit"].iloc[0])
                    if not region_data.empty
                    else "Value",
                )

                fig_energy = px.line(
                    region_data,
                    x="year",
                    y="value",
                    color="mode",
                    markers=True,
                    title=f"{selected_indicator} by Vehicle Mode",
                    labels={
                        "year": "Year",
                        "value": y_axis_label,
                        "mode": "Vehicle Mode",
                    },
                )

            fig_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_energy,
                use_container_width=True,
            )

            st.divider()

            st.subheader("Indicator Data")

            st.dataframe(
                region_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

            units = region_data["unit"].dropna().unique()

            if len(units) > 0:

                st.caption(
                    "Source unit: " + ", ".join(map(str, units))
                )

            if selected_indicator in [
                "Oil displacement Mlge",
                "Oil displacement, Mbd",
            ]:

                st.info(
                    "Oil displacement estimates the fuel displaced "
                    "through EV use. It is not a direct measure of "
                    "national oil imports, oil dependence or overall "
                    "energy security."
                )

            show_source("IEA Global EV Data Explorer.")


# =========================================================
# 10. COUNTRY INTELLIGENCE
# =========================================================

elif page == "Country Intelligence":

    st.title("Country Intelligence")

    st.markdown(
        """
        Explore the EV transition profile of an individual country,
        including adoption, economic indicators and available
        infrastructure information.
        """
    )

    countries = sorted(df["country"].unique())

    selected_country = st.selectbox(
        "Select country",
        countries,
        index=(
            countries.index("Germany")
            if "Germany" in countries
            else 0
        ),
    )

    country_data = df[
        df["country"] == selected_country
    ].sort_values("year").copy()

    latest_country_data = country_data.iloc[-1]

    country_year = int(latest_country_data["year"])

    st.subheader(f"{selected_country} — Country Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Latest EV Sales Share",
        format_percentage(latest_country_data["ev_sales_share"]),
    )

    col2.metric(
        "GDP Per Capita",
        (
            f"${latest_country_data['gdp_per_capita']:,.0f}"
            if pd.notna(latest_country_data["gdp_per_capita"])
            else "Unavailable"
        ),
    )

    col3.metric(
        "Population",
        format_number(latest_country_data["population"]),
    )

    st.caption(
        f"Latest available country data year: {country_year}"
    )

    st.divider()

    # -----------------------------------------------------
    # HISTORICAL EV ADOPTION
    # -----------------------------------------------------

    st.subheader("Historical EV Adoption")

    fig_country = px.line(
        country_data,
        x="year",
        y="ev_sales_share",
        markers=True,
        title=f"EV Sales Share in {selected_country}",
        labels={
            "year": "Year",
            "ev_sales_share": "EV Sales Share (%)",
        },
    )

    fig_country.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_country,
        use_container_width=True,
    )

    st.divider()

    # -----------------------------------------------------
    # ECONOMIC DEVELOPMENT
    # -----------------------------------------------------

    st.subheader("Economic Development")

    col1, col2 = st.columns(2)

    with col1:

        fig_gdp = px.line(
            country_data,
            x="year",
            y="gdp_per_capita",
            markers=True,
            title="GDP Per Capita Over Time",
            labels={
                "year": "Year",
                "gdp_per_capita": "GDP Per Capita (US$)",
            },
        )

        fig_gdp.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_gdp,
            use_container_width=True,
        )

    with col2:

        fig_population = px.line(
            country_data,
            x="year",
            y="population",
            markers=True,
            title="Population Over Time",
            labels={
                "year": "Year",
                "population": "Population",
            },
        )

        fig_population.update_layout(
            template="plotly_white",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )

    st.divider()

    # -----------------------------------------------------
    # ENERGY AND INFRASTRUCTURE INDICATORS
    # -----------------------------------------------------

    st.subheader(
        "Available Energy and Infrastructure Indicators"
    )

    if energy.empty:

        st.warning(
            "Energy indicator data is unavailable."
        )

    else:

        energy_country = country_name_for_energy(
            selected_country
        )

        country_energy = energy[
            energy["region"] == energy_country
        ].copy()

        if country_energy.empty:

            if selected_country == "Germany":

                st.info(
                    """
                    Germany is included within the IEA Europe aggregate.

                    The available dataset does not provide separate
                    Germany-level values for these energy indicators.

                    Select **Europe** on the Energy & Infrastructure
                    page to explore the available regional data.
                    """
                )

            else:

                st.warning(
                    "No separate country-level energy or infrastructure "
                    "records were found for this country in the available "
                    "IEA energy dataset."
                )

        else:

            st.caption(
                "Energy indicators are available for selected IEA "
                "regions and aggregates, rather than every individual "
                "country."
            )

            available_indicators = sorted(
                country_energy["indicator"].unique()
            )

            selected_country_indicator = st.selectbox(
                "Select energy indicator",
                available_indicators,
                key="country_energy_indicator",
            )

            country_indicator_data = country_energy[
                country_energy["indicator"]
                == selected_country_indicator
            ].copy()

            unit_labels = {
                "EV charging points": "Number of Charging Points",
                "Electricity demand": "Electricity demand (GWh)",
                "Battery deployment": "Battery deployment (GWh)",
                "Oil displacement Mlge":
                    "Million litres of gasoline equivalent (Mlge)",
                "Oil displacement, Mbd":
                    "Million barrels per day (Mbd)",
            }

            y_axis_label = unit_labels.get(
                selected_country_indicator,
                "Value",
            )

            color_column = (
                "powertrain"
                if selected_country_indicator == "EV charging points"
                else "mode"
            )

            legend_title = (
                "Charging Category"
                if color_column == "powertrain"
                else "Vehicle Mode"
            )

            fig_country_energy = px.line(
                country_indicator_data,
                x="year",
                y="value",
                color=color_column,
                markers=True,
                title=(
                    f"{selected_country_indicator} — "
                    f"{selected_country}"
                ),
                labels={
                    "year": "Year",
                    "value": y_axis_label,
                    color_column: legend_title,
                },
            )

            fig_country_energy.update_layout(
                template="plotly_white",
                hovermode="x unified",
                xaxis_title="Year",
                yaxis_title=y_axis_label,
            )

            fig_country_energy.update_xaxes(
                tickmode="linear",
                dtick=1,
            )

            st.plotly_chart(
                fig_country_energy,
                use_container_width=True,
            )

            st.dataframe(
                country_indicator_data.sort_values(
                    ["year", "mode", "powertrain"],
                    na_position="last",
                ),
                use_container_width=True,
                hide_index=True,
            )

    st.divider()

    # -----------------------------------------------------
    # COUNTRY HISTORICAL DATA
    # -----------------------------------------------------

    st.subheader("Country Historical Data")

    st.dataframe(
        country_data,
        use_container_width=True,
        hide_index=True,
    )

    show_source(
        "IEA Global EV Data Explorer and World Bank."
    )


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")


# =========================================================
# 11. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("EV Transition Intelligence")
st.sidebar.caption("Data analysis and forecasting dashboard")
