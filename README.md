# India Air Quality Analysis

A data analytics project looking at 1 year of daily air quality across 10 major Indian cities using Python, Pandas, Plotly, and Streamlit.

**Live Dashboard:** https://india-aqi-project-brrybszkw9qcrswdvdcybu.streamlit.app/

## About the Data
- **Source**: Open-Meteo Air Quality API (free API, no key needed)
- **Cities**: Delhi, Lucknow, Jaipur, Mumbai, Pune, Ahmedabad, Bengaluru, Chennai, Hyderabad, Kolkata
- **Columns**: `date`, `city`, `region`, `aqi`, `aqi_category`, `pm2_5`, `pm10`, `no2`, `ozone`, `exceeds_who`, `exceeds_india`, `season`

## Files
- `get_data.py` - fetches hourly data from the API and saves daily averages to `data/aqi_india.csv`
- `analysis.ipynb` - Jupyter notebook for exploring the dataset
- `app.py` - Streamlit dashboard with filters and interactive charts
- `data/aqi_india.csv` - saved dataset (3,650 rows)
- `requirements.txt` - packages needed to run the project

## How to Run

1. Install packages:
   ```bash
   pip install -r requirements.txt
   ```

2. (Optional) Download fresh data:
   ```bash
   python get_data.py
   ```

3. Run the dashboard:
   ```bash
   streamlit run app.py
   ```

## Main Observations
- North Indian cities (especially Delhi and Lucknow) spike heavily during Winter and Post-Monsoon months.
- Monsoon brings down pollution across almost every city.
- Most cities cross the WHO PM2.5 guideline (15 µg/m³) on the majority of days.
