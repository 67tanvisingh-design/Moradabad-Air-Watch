
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# Page configuration
st.set_page_config(
    page_title="Moradabad Air Watch",
    page_icon="🌿",
    layout="wide"
)

st.markdown("""

<style>
.stApp {
    background: linear-gradient(
        135deg,
        #fff7fb,
        #fce8f2,
        #fffafd
    );
}

h1 {
    color: #a83d75;
    font-weight: 800;
}

h2, h3 {
    color: #a64d79;
}

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.9);
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #f0c5dc;
    box-shadow: 0 4px 14px rgba(179,77,131,0.08);
}

[data-testid="stMetricValue"] {
    color: #a83d75;
    font-weight: 700;
}

[data-testid="stMetricLabel"] {
    color: #87516d;
}

div[data-testid="stPlotlyChart"] {
    background: white;
    padding: 12px;
    border-radius: 18px;
    border: 1px solid #f3d6e5;
}

.stSelectbox > div > div {
    border-radius: 12px;
}

hr {
    border-color: #edc5da;
}
</style>


# Project title
st.title("🌸 Moradabad Air Watch")
st.caption("Air Quality Monitoring & Data Analytics")
st.markdown("---")

# Moradabad coordinates
LATITUDE = 28.8386
LONGITUDE = 78.7733

# AQI category function (US AQI scale)
def get_aqi_category(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"

# Fetch air quality data
@st.cache_data(ttl=1800)
def get_air_quality():

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": "us_aqi,pm2_5,pm10,nitrogen_dioxide,ozone",
        "hourly": "us_aqi,pm2_5,pm10",
        "past_days": 1,
        "forecast_days": 2,
        "timezone": "Asia/Kolkata"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()
    return response.json()


# Main dashboard
try:
    data = get_air_quality()

    current = data["current"]

    # Current AQI
    aqi_value = current.get("us_aqi")

    st.subheader("📍 Current Air Quality")
    st.write("Moradabad, Uttar Pradesh, India")

    if pd.notna(aqi_value):

        aqi = float(aqi_value)
        category = get_aqi_category(aqi)

        category_colors = {
            "Good": "#269b65",
            "Moderate": "#c49a24",
            "Unhealthy for Sensitive Groups": "#d98235",
            "Unhealthy": "#d94b65",
            "Very Unhealthy": "#9955a5",
            "Hazardous": "#783d48"
        }

        aqi_color = category_colors[category]

        col1, col2 = st.columns([1, 2])

        with col1:
            st.metric(
                "Current US AQI",
                f"{aqi:.0f}"
            )

        with col2:
            st.markdown(
                f"""
                <div style="
                    background-color:{aqi_color}18;
                    border:1px solid {aqi_color};
                    padding:18px;
                    border-radius:14px;
                    margin-top:5px;
                ">
                    <h3 style="color:{aqi_color};">
                        {category}
                    </h3>
                    <p>Current model-estimated air quality</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    else:
        aqi = None
        st.warning("Current AQI data is unavailable.")

    st.markdown("---")
    st.subheader("🌿 Pollutant Measurements")

    pollutants = [
        ("PM2.5", "pm2_5"),
        ("PM10", "pm10"),
        ("Nitrogen Dioxide", "nitrogen_dioxide"),
        ("Ozone", "ozone")
    ]

    columns = st.columns(4)

    for column, (name, key) in zip(columns, pollutants):

        value = current.get(key)

        with column:
            if pd.notna(value):
                st.metric(
                    name,
                    f"{value:.2f} µg/m³"
                )
            else:
                st.metric(name, "Unavailable")

    st.caption(
        "Data source: Open-Meteo Air Quality API. "
        "Values are model estimates, not local station measurements."
    )

    st.caption(
        f"Last current-data timestamp: {current.get('time', 'Unavailable')}"
    )

    st.markdown("---")

    
    st.subheader("📊 Air Quality Trends")

    hourly = data["hourly"]

    df = pd.DataFrame({
        "Time": pd.to_datetime(hourly["time"]),
        "US AQI": hourly["us_aqi"],
        "PM2.5": hourly["pm2_5"],
        "PM10": hourly["pm10"]
    })

    # Historical readings only (exclude forecast)
    historical_df = df[
        df["Time"] <= pd.to_datetime(current["time"])
    ].copy()

    st.markdown("---")
    st.subheader("📊 Statistical Analysis")

    st.caption(
        "Descriptive statistics of historical "
        "model-based air quality readings."
    )

    if not historical_df.empty:

        stats = historical_df[
            ["US AQI", "PM2.5", "PM10"]
        ].agg([
            "mean",
            "median",
            "max",
            "std"
        ]).round(2)

        stats.index = [
            "Mean (Average)",
            "Median",
            "Maximum",
            "Standard Deviation"
        ]

        st.dataframe(
            stats,
            use_container_width=True
        )

    else:
        st.warning(
            "Historical readings are not available yet."
        )

    # Correlation Analysis
    st.markdown("---")
    st.subheader("🔗 Correlation Analysis")

    st.caption(
        "Explore relationships between air quality variables."
    )

    correlation_data = historical_df[
        ["US AQI", "PM2.5", "PM10"]
    ].dropna()

    if len(correlation_data) >= 2:

        correlation_matrix = (
            correlation_data.corr()
        ).round(2)

        correlation_fig = px.imshow(
            correlation_matrix,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale=[
                "#e8b4d0",
                "#ffffff",
                "#b34d83"
            ],
            zmin=-1,
            zmax=1,
            title="Air Quality Correlation Heatmap"
        )

        correlation_fig.update_layout(
            paper_bgcolor="white",
            plot_bgcolor="white"
        )

        st.plotly_chart(
            correlation_fig,
            use_container_width=True
        )

        st.write("Correlation Matrix")

        st.dataframe(
            correlation_matrix,
            use_container_width=True
        )

    else:
        st.warning(
            "Not enough data for correlation analysis."
        )

    # Automatic Data Insights
    st.markdown("---")
    st.subheader("💡 Automatic Data Insights")

    if not historical_df.empty:

        # 1. Average AQI
        avg_aqi = historical_df["US AQI"].mean()

        st.info(
            f"📍 Average historical US AQI: "
            f"{avg_aqi:.2f}"
        )

        # 2. Most variable pollutant
        pollutant_std = historical_df[
            ["PM2.5", "PM10"]
        ].std()

        most_variable = pollutant_std.idxmax()

        st.write(
            f"📊 Most variable pollutant: "
            f"**{most_variable}**"
        )

        # 3. Highest pollutant reading
        pollutant_max = historical_df[
            ["PM2.5", "PM10"]
        ].max()

        highest_pollutant = pollutant_max.idxmax()

        st.write(
            f"🔎 Highest pollutant reading: "
            f"**{highest_pollutant}** "
            f"({pollutant_max.max():.2f} µg/m³)"
        )

        # 4. Pollutant correlation
        if len(historical_df) >= 2:

            pm_correlation = historical_df[
                ["PM2.5", "PM10"]
            ].corr().iloc[0, 1]

            if pd.notna(pm_correlation):

                if pm_correlation >= 0.7:
                    relationship = "strong positive"

                elif pm_correlation >= 0.3:
                    relationship = "moderate positive"

                elif pm_correlation <= -0.7:
                    relationship = "strong negative"

                elif pm_correlation <= -0.3:
                    relationship = "moderate negative"

                else:
                    relationship = "weak linear"

                st.write(
                    f"🔗 PM2.5 and PM10 show a "
                    f"**{relationship} relationship** "
                    f"(correlation: {pm_correlation:.2f})."
                )

        # 5. Data variation warning
        aqi_std = historical_df["US AQI"].std()

        if pd.notna(aqi_std) and aqi_std < 1:
            st.warning(
                "⚠️ AQI readings have very little "
                "variation. Correlations involving "
                "AQI may be unreliable."
            )

    else:
        st.warning(
            "Not enough historical data to generate insights."
        )

    # Pollutant Comparison Dashboard
    st.markdown("---")
    st.subheader("🌿 Pollutant Comparison Dashboard")

    comparison_df = historical_df[
        ["Time", "PM2.5", "PM10"]
    ].dropna()

    if not comparison_df.empty:

        # Calculate average concentrations
        pollutant_averages = comparison_df[
            ["PM2.5", "PM10"]
        ].mean()

        # Display average comparison
        average_df = pd.DataFrame({
            "Pollutant": ["PM2.5", "PM10"],
            "Average Concentration": [
                pollutant_averages["PM2.5"],
                pollutant_averages["PM10"]
            ]
        })

        comparison_fig = px.bar(
            average_df,
            x="Pollutant",
            y="Average Concentration",
            color="Pollutant",
            title="Average Pollutant Concentration",
            color_discrete_sequence=[
                "#d65a91", "#9575cd"
            ],
            text_auto=".2f"
        )

        comparison_fig.update_layout(
            paper_bgcolor="white",
            plot_bgcolor="white",
            showlegend=False,
            yaxis_title="Concentration (µg/m³)"
        )

        st.plotly_chart(
            comparison_fig,
            use_container_width=True
        )

        # Identify highest average pollutant
        highest_avg = pollutant_averages.idxmax()

        st.info(
            f"📊 Higher average concentration: "
            f"**{highest_avg}** "
            f"({pollutant_averages.max():.2f} µg/m³)"
        )

        # Interactive pollutant selection
        st.markdown("### 🔍 Explore Individual Pollutants")

        selected_pollutant = st.selectbox(
            "Choose a pollutant",
            ["PM2.5", "PM10"]
        )

        # Display selected pollutant trend
        selected_fig = px.line(
            comparison_df,
            x="Time",
            y=selected_pollutant,
            title=f"{selected_pollutant} Concentration Over Time",
            markers=True,
            color_discrete_sequence=["#d65a91"]
        )

        selected_fig.update_layout(
            paper_bgcolor="white",
            plot_bgcolor="white",
            yaxis_title="Concentration (µg/m³)",
            xaxis_title="Date and Time"
        )

        st.plotly_chart(
            selected_fig,
            use_container_width=True
        )

    else:
        st.warning(
            "Not enough pollutant data for comparison."
        )

    # Historical Pollution Analysis
    st.markdown("---")
    st.subheader("📅 Historical Pollution Analysis")

    if not historical_df.empty:

        daily_df = historical_df.copy()

        daily_df["Date"] = (
            pd.to_datetime(daily_df["Time"]).dt.floor("D")
        )

        daily_summary = (
            daily_df.groupby("Date", as_index=False)
            [["US AQI", "PM2.5", "PM10"]]
            .mean()
            .round(2)
        )

        if not daily_summary.empty:

            # Daily averages
            st.markdown("### Daily Average Readings")

            st.dataframe(
                daily_summary,
                use_container_width=True,
                hide_index=True
            )

            # Highest and lowest AQI days
            highest_day = daily_summary.loc[
                daily_summary["US AQI"].idxmax()
            ]

            lowest_day = daily_summary.loc[
                daily_summary["US AQI"].idxmin()
            ]

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Highest Daily AQI",
                    round(highest_day["US AQI"], 2),
                    help=str(highest_day["Date"].date())
                )

            with col2:
                st.metric(
                    "Lowest Daily AQI",
                    round(lowest_day["US AQI"], 2),
                    help=str(lowest_day["Date"].date())
                )

            # Select pollutant
            st.markdown("### Explore Daily Trends")

            daily_pollutant = st.selectbox(
                "Choose a variable",
                ["US AQI", "PM2.5", "PM10"],
                key="daily_pollutant"
            )

            # Daily trend chart
            daily_fig = px.line(
                daily_summary,
                x="Date",
                y=daily_pollutant,
                markers=True,
                title=f"Daily {daily_pollutant} Trend",
                color_discrete_sequence=["#d65a91"]
            )

            daily_fig.update_layout(
                paper_bgcolor="white",
                plot_bgcolor="white",
                xaxis_title="Date",
                yaxis_title=daily_pollutant
            )

            st.plotly_chart(
                daily_fig,
                use_container_width=True
            )

    else:
        st.warning(
            "Historical data is not available."
        )

    fig = px.line(
        df,
        x="Time",
        y=["PM2.5", "PM10"],
        title="Hourly Particulate Matter Trends",
        markers=True,
        color_discrete_sequence=["#d65b9a", "#8e70c7"]
    )

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        legend_title="Pollutants"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("📈 AQI History & Forecast")

    
    st.markdown("---")
    st.subheader("📈 AQI Trend Analysis")

    # Remove missing AQI values
    aqi_df = df.dropna(subset=["US AQI"]).copy()

    # Arrange readings by time
    aqi_df = aqi_df.sort_values("Time")

    if len(aqi_df) > 1:

        aqi_fig = px.line(
            aqi_df,
            x="Time",
            y="US AQI",
            title="Hourly US AQI Trend",
            markers=True,
            color_discrete_sequence=["#b34d83"]
        )

        aqi_fig.update_yaxes(
            rangemode="tozero",
            title="US AQI"
        )

        aqi_fig.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis_title="Date and Time"
        )

        st.plotly_chart(
            aqi_fig,
            use_container_width=True
        )

    else:
        st.warning("Not enough AQI readings to display a trend.")


except Exception as error:
    st.error("Unable to load air quality data.")
    st.write("Please check your internet connection.")
    st.caption(f"Technical details: {error}")

# Footer
st.markdown("---")
st.caption("Made with Python and Streamlit | Moradabad Air Watch 🌸")

