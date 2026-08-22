import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather_code_description(code):
    """Return a readable description for an Open-Meteo weather code."""
    weather_codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snow fall",
        73: "Moderate snow fall",
        75: "Heavy snow fall",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return weather_codes.get(code, "Unknown weather condition")


def get_city_coordinates(city_name):
    """Look up a city and return its latitude, longitude, and display name."""
    params = {
        "name": city_name,
        "count": 1,
        "language": "en",
        "format": "json",
    }

    try:
        response = requests.get(GEOCODING_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Error retrieving coordinates for '{city_name}': {exc}") from exc

    data = response.json()
    results = data.get("results", [])

    if not results:
        raise LookupError(f"City '{city_name}' was not found.")

    result = results[0]
    latitude = result.get("latitude")
    longitude = result.get("longitude")
    display_name = result.get("name", city_name)

    if latitude is None or longitude is None:
        raise ValueError(f"Coordinates for '{city_name}' are missing from the API response.")

    return latitude, longitude, display_name


def get_current_weather(latitude, longitude):
    """Fetch and return the current weather for provided coordinates."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,wind_speed_10m,weather_code",
        "timezone": "auto",
    }

    try:
        response = requests.get(FORECAST_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Error retrieving current weather for coordinates ({latitude}, {longitude}): {exc}"
        ) from exc

    data = response.json()
    current = data.get("current")

    if current is None:
        raise ValueError("No current weather data was returned for the location.")

    code = current.get("weather_code")

    return {
        "temperature": current.get("temperature_2m"),
        "wind_speed": current.get("wind_speed_10m"),
        "weather_code": code,
        "description": get_weather_code_description(code),
    }


def get_daily_forecast(latitude, longitude, days=7):
    """Fetch and return daily forecast for the specified number of days."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,weather_code,wind_speed_10m_max",
        "timezone": "auto",
    }

    try:
        response = requests.get(FORECAST_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Error retrieving daily forecast: {exc}") from exc

    data = response.json()
    daily = data.get("daily")

    if daily is None:
        raise ValueError("No daily forecast data was returned.")

    forecast_list = []
    for i in range(min(days, len(daily.get("time", [])))):
        date = daily["time"][i]
        forecast_list.append({
            "date": date,
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "wind_speed": daily["wind_speed_10m_max"][i],
            "weather_code": daily["weather_code"][i],
            "description": get_weather_code_description(daily["weather_code"][i]),
        })

    return forecast_list


def get_monthly_forecast(latitude, longitude):
    """Fetch and return monthly forecast summary (30 days)."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum",
        "timezone": "auto",
    }

    try:
        response = requests.get(FORECAST_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Error retrieving monthly forecast: {exc}") from exc

    data = response.json()
    daily = data.get("daily")

    if daily is None:
        raise ValueError("No monthly forecast data was returned.")

    times = daily["time"][:30]
    temps_max = daily["temperature_2m_max"][:30]
    temps_min = daily["temperature_2m_min"][:30]
    precip = daily.get("precipitation_sum", [0] * 30)[:30]

    avg_temp_max = sum(temps_max) / len(temps_max) if temps_max else 0
    avg_temp_min = sum(temps_min) / len(temps_min) if temps_min else 0
    total_precip = sum(precip)

    return {
        "period": f"{times[0]} to {times[-1]}",
        "avg_temp_max": round(avg_temp_max, 1),
        "avg_temp_min": round(avg_temp_min, 1),
        "total_precipitation": round(total_precip, 1),
        "days_count": len(times),
    }


def display_current_weather(city_name, weather_data):
    """Display current weather information."""
    print(f"\n{'='*50}")
    print(f"Current Weather for {city_name}")
    print(f"{'='*50}")
    print(f"Temperature: {weather_data['temperature']}°C")
    print(f"Wind Speed: {weather_data['wind_speed']} km/h")
    print(f"Condition: {weather_data['description']}")


def display_daily_forecast(forecast_list):
    """Display daily forecast."""
    print(f"\n{'='*50}")
    print(f"7-Day Forecast")
    print(f"{'='*50}")
    for day in forecast_list:
        print(f"\n{day['date']}:")
        print(f"  Max Temp: {day['temp_max']}°C | Min Temp: {day['temp_min']}°C")
        print(f"  Wind Speed: {day['wind_speed']} km/h")
        print(f"  Condition: {day['description']}")


def display_monthly_forecast(monthly_data):
    """Display monthly forecast summary."""
    print(f"\n{'='*50}")
    print(f"30-Day Forecast Summary")
    print(f"{'='*50}")
    print(f"Period: {monthly_data['period']}")
    print(f"Average Max Temperature: {monthly_data['avg_temp_max']}°C")
    print(f"Average Min Temperature: {monthly_data['avg_temp_min']}°C")
    print(f"Total Precipitation: {monthly_data['total_precipitation']} mm")


def main():
    """Run the weather application."""
    print("Welcome to the Open-Meteo Weather App")
    print("Enter a city name to get current, daily, and monthly forecasts. Type 'quit' to exit.\n")

    while True:
        city_name = input("City name: ").strip()

        if not city_name:
            print("Please enter a city name.")
            continue

        if city_name.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            return

        try:
            latitude, longitude, city_display_name = get_city_coordinates(city_name)
            weather_data = get_current_weather(latitude, longitude)
            daily_forecast = get_daily_forecast(latitude, longitude, days=7)
            monthly_forecast = get_monthly_forecast(latitude, longitude)

            display_current_weather(city_display_name, weather_data)
            display_daily_forecast(daily_forecast)
            display_monthly_forecast(monthly_forecast)

        except LookupError as exc:
            print(f"Error: {exc}")
        except (RuntimeError, ValueError) as exc:
            print(f"API error: {exc}")
        except Exception as exc:
            print(f"Unexpected error: {exc}")

        print()


if __name__ == "__main__":
    main()
