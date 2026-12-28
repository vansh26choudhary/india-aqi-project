import os
from datetime import date, timedelta
import requests
import pandas as pd

# cities we are checking (name, region, lat, lon)
cities = [
    ("Delhi", "North", 28.6139, 77.2090),
    ("Lucknow", "North", 26.8467, 80.9462),
    ("Jaipur", "North", 26.9124, 75.7873),
    ("Mumbai", "West", 19.0760, 72.8777),
    ("Pune", "West", 18.5204, 73.8567),
    ("Ahmedabad", "West", 23.0225, 72.5714),
    ("Bengaluru", "South", 12.9716, 77.5946),
    ("Chennai", "South", 13.0827, 80.2707),
    ("Hyderabad", "South", 17.3850, 78.4867),
    ("Kolkata", "East", 22.5726, 88.3639),
]

end_date = (date.today() - timedelta(days=1)).isoformat()
start_date = (date.today() - timedelta(days=365)).isoformat()

print("Getting data from", start_date, "to", end_date)

all_data = []

for city, region, lat, lon in cities:
    print("Fetching:", city)
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "pm2_5,pm10,nitrogen_dioxide,ozone,us_aqi",
        "start_date": start_date,
        "end_date": end_date,
        "timezone": "Asia/Kolkata",
    }

    res = requests.get(url, params=params, timeout=30)
    data = res.json()
    hourly = data["hourly"]

    df = pd.DataFrame({
        "time": pd.to_datetime(hourly["time"]),
        "pm2_5": hourly["pm2_5"],
        "pm10": hourly["pm10"],
        "no2": hourly["nitrogen_dioxide"],
        "ozone": hourly["ozone"],
        "aqi": hourly["us_aqi"],
    })

    # convert hourly data to daily average
    df["date"] = df["time"].dt.date
    daily = df.groupby("date", as_index=False)[["pm2_5", "pm10", "no2", "ozone", "aqi"]].mean().round(2)
    daily["city"] = city
    daily["region"] = region
    all_data.append(daily)

final_df = pd.concat(all_data, ignore_index=True)
final_df = final_df.dropna(subset=["pm2_5", "pm10", "aqi"])


def get_season(m):
    if m in [12, 1, 2]:
        return "Winter"
    elif m in [3, 4, 5]:
        return "Summer"
    elif m in [6, 7, 8, 9]:
        return "Monsoon"
    else:
        return "Post-Monsoon"


def get_category(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Unhealthy (Sensitive)"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"


dates = pd.to_datetime(final_df["date"])
final_df["season"] = dates.dt.month.apply(get_season)
final_df["aqi_category"] = final_df["aqi"].apply(get_category)

# WHO 24hr PM2.5 limit = 15, India CPCB limit = 60
final_df["exceeds_who"] = final_df["pm2_5"] > 15.0
final_df["exceeds_india"] = final_df["pm2_5"] > 60.0

final_df = final_df[
    [
        "date", "city", "region", "aqi", "aqi_category",
        "pm2_5", "pm10", "no2", "ozone",
        "exceeds_who", "exceeds_india", "season"
    ]
]
final_df = final_df.sort_values(["date", "city"]).reset_index(drop=True)

os.makedirs("data", exist_ok=True)
final_df.to_csv("data/aqi_india.csv", index=False)
print("Saved", len(final_df), "rows to data/aqi_india.csv")
