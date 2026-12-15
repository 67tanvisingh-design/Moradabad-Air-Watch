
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

# Custom design
st.markdown("""
<style>
.stApp {
    background-color: #fff7fb;
}
h1 {
    color: #b34d83;
}
h2, h3 {
    color: #a64d79;
}
[data-testid="stMetric"] {
    background-color: #ffffff;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #f2cce0;
}
</style>
""", unsafe_allow_html=True)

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

    aqi = current["us_aqi"]

    st.subheader("📍 Current Air Quality")
    st.write("Moradabad, Uttar Pradesh, India")

    st.metric(
        label="US AQI (Model Estimate)",
        value=aqi,
        delta=get_aqi_category(aqi)
    )

    st.markdown("---")
    st.subheader("🌿 Pollutant Measurements")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "PM2.5",
        f"{current['pm2_5']} µg/m³"
    )

    col2.metric(
        "PM10",
        f"{current['pm10']} µg/m³"
    )

    col3.metric(
        "Nitrogen Dioxide",
        f"{current['nitrogen_dioxide']} µg/m³"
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

