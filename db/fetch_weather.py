import requests
import csv
from pathlib import Path

# Set up the data folder
data_folder = Path(__file__).parent / "data"
data_folder.mkdir(exist_ok=True)

# Historical weather API
url = "https://archive-api.open-meteo.com/v1/archive"

# Specify the location, dates and weather variables
params = {
    "latitude": 42.2968,
    "longitude": -71.2924,
    "start_date": "2025-11-02",
    "end_date": "2026-11-01",
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
    "temperature_unit": "fahrenheit",
    "timezone": "America/New_York"
}

# Retrieve the weather data
response = requests.get(url, params=params, timeout=60)
response.raise_for_status()

data = response.json()

# Extract daily weather data
daily = data["daily"]

# Create a list of weather records
weather = []

for i in range(len(daily["time"])):

    weather_date = daily["time"][i]
    temperature_max = daily["temperature_2m_max"][i]
    temperature_min = daily["temperature_2m_min"][i]
    precipitation = daily["precipitation_sum"][i]
    weather_code = daily["weather_code"][i]

    weather.append([
        weather_date,
        temperature_max,
        temperature_min,
        precipitation,
        weather_code
    ])

# Save the weather records into a CSV file
with open(data_folder / "weather.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "weather_date",
        "temperature_max",
        "temperature_min",
        "precipitation",
        "weather_code"
    ])

    writer.writerows(weather)

print(f"Created {len(weather)} daily weather records")
print("Weather data saved to weather.csv")