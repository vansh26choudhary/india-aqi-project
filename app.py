import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="India AQI Dashboard", layout="wide")

st.title("India Air Quality Dashboard")
st.write("Comparing daily air pollution across 10 Indian cities over the last 1 year.")

data_path = os.path.join(os.path.dirname(__file__), "data", "aqi_india.csv")

if not os.path.exists(data_path):
    st.error("data/aqi_india.csv not found. Please run python get_data.py first.")
    st.stop()


@st.cache_data
def get_csv_data(path):
    data = pd.read_csv(path)
    data["date"] = pd.to_datetime(data["date"])
    return data


df = get_csv_data(data_path)

# sidebar filters
st.sidebar.header("Filters")

all_regions = sorted(df["region"].unique())
selected_regions = st.sidebar.multiselect("Select Region", all_regions, default=all_regions)

if selected_regions:
    city_options = sorted(df[df["region"].isin(selected_regions)]["city"].unique())
else:
    city_options = sorted(df["city"].unique())

selected_cities = st.sidebar.multiselect("Select Cities", city_options, default=city_options)

min_d = df["date"].min().date()
max_d = df["date"].max().date()
date_range = st.sidebar.date_input("Select Date Range", value=(min_d, max_d), min_value=min_d, max_value=max_d)

metric_names = {
    "aqi": "US AQI",
    "pm2_5": "PM2.5 (µg/m³)",
    "pm10": "PM10 (µg/m³)",
    "no2": "NO2 (µg/m³)",
    "ozone": "Ozone (µg/m³)",
}
metric = st.sidebar.selectbox("Select Pollutant", list(metric_names.keys()), format_func=lambda x: metric_names[x])
label = metric_names[metric]

# filter the dataframe
filtered = df.copy()
if selected_regions:
    filtered = filtered[filtered["region"].isin(selected_regions)]
if selected_cities:
    filtered = filtered[filtered["city"].isin(selected_cities)]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start = pd.to_datetime(date_range[0])
    end = pd.to_datetime(date_range[1])
    filtered = filtered[(filtered["date"] >= start) & (filtered["date"] <= end)]

if filtered.empty:
    st.warning("No data found for the selected filters.")
    st.stop()

# top metrics
city_means = filtered.groupby("city")[metric].mean()
worst_city = city_means.idxmax()
best_city = city_means.idxmin()
who_percent = filtered["exceeds_who"].mean() * 100
good_percent = (filtered["aqi"] <= 50).mean() * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("Average " + label, f"{filtered[metric].mean():.1f}")
col2.metric("Most Polluted", worst_city, f"{city_means[worst_city]:.1f} avg", delta_color="inverse")
col3.metric("Cleanest City", best_city, f"{city_means[best_city]:.1f} avg")
col4.metric("Days > WHO PM2.5", f"{who_percent:.1f}%", f"{good_percent:.1f}% Good AQI days", delta_color="off")

st.divider()

# row 1 charts
left, right = st.columns((1.3, 1))

with left:
    st.subheader("City-wise Average " + label)
    city_df = filtered.groupby(["city", "region"], as_index=False)[metric].mean().sort_values(metric)
    fig1 = px.bar(
        city_df,
        x=metric,
        y="city",
        color=metric,
        orientation="h",
        color_continuous_scale="YlOrRd",
        hover_data=["region"],
        labels={metric: label, "city": "City"},
    )
    if metric == "pm2_5":
        fig1.add_vline(x=15, line_dash="dash", line_color="green", annotation_text="WHO Limit (15)")
        fig1.add_vline(x=60, line_dash="dot", line_color="red", annotation_text="India Limit (60)")
    fig1.update_layout(height=380, coloraxis_showscale=False)
    st.plotly_chart(fig1, width="stretch")

with right:
    st.subheader("AQI Category Breakdown")
    order = ["Good", "Moderate", "Unhealthy (Sensitive)", "Unhealthy", "Very Unhealthy", "Hazardous"]
    colors = {
        "Good": "#2ecc71",
        "Moderate": "#f1c40f",
        "Unhealthy (Sensitive)": "#e67e22",
        "Unhealthy": "#e74c3c",
        "Very Unhealthy": "#8e44ad",
        "Hazardous": "#6c1d45",
    }
    cat_df = filtered["aqi_category"].value_counts().reindex(order, fill_value=0).reset_index()
    cat_df.columns = ["Category", "Days"]
    cat_df = cat_df[cat_df["Days"] > 0]

    fig2 = px.pie(
        cat_df,
        names="Category",
        values="Days",
        hole=0.45,
        color="Category",
        color_discrete_map=colors,
    )
    fig2.update_layout(height=380)
    st.plotly_chart(fig2, width="stretch")

# row 2 charts
c_left, c_right = st.columns((1.5, 1))

with c_left:
    st.subheader("Monthly Trend - " + label)
    monthly = filtered.copy()
    monthly["month"] = monthly["date"].dt.to_period("M").dt.to_timestamp()
    monthly = monthly.groupby(["month", "city"], as_index=False)[metric].mean()
    fig3 = px.line(
        monthly,
        x="month",
        y=metric,
        color="city",
        markers=True,
        labels={"month": "Month", metric: label, "city": "City"},
    )
    fig3.update_layout(height=360)
    st.plotly_chart(fig3, width="stretch")

with c_right:
    st.subheader("Season Comparison")
    seasons = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
    season_df = filtered.groupby(["season", "region"], as_index=False)[metric].mean()
    fig4 = px.bar(
        season_df,
        x="season",
        y=metric,
        color="region",
        barmode="group",
        category_orders={"season": seasons},
        labels={"season": "Season", metric: label, "region": "Region"},
    )
    fig4.update_layout(height=360)
    st.plotly_chart(fig4, width="stretch")

# simple insights box
worst_season = filtered.groupby("season")[metric].mean().idxmax()
best_season = filtered.groupby("season")[metric].mean().idxmin()
india_percent = filtered["exceeds_india"].mean() * 100

st.subheader("Summary")
st.info(
    f"• Worst season: **{worst_season}** | Cleanest season: **{best_season}**\n\n"
    f"• **{who_percent:.1f}%** of days crossed the WHO PM2.5 limit (15 µg/m³), and "
    f"**{india_percent:.1f}%** crossed India's limit (60 µg/m³).\n\n"
    f"• **{worst_city}** had the highest average ({city_means[worst_city]:.1f}) and "
    f"**{best_city}** had the lowest ({city_means[best_city]:.1f})."
)

with st.expander("Show Data Table & Download"):
    st.dataframe(filtered.sort_values(["date", "city"], ascending=[False, True]), width="stretch")
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("Download Filtered CSV", data=csv, file_name="filtered_india_aqi.csv", mime="text/csv")
