# Weather Application

This is a simple weather application that utilizes the Open-Meteo API to provide current weather information based on user input for a city name.

## Project Structure

```
weather-app
├── src
│   ├── __init__.py
│   ├── main.py
│   ├── weather_api.py
│   └── utils.py
├── .gitignore
├── README.md
├── requirements.txt
└── .env.example
```

## Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd weather-app
   ```

2. **Create a virtual environment** (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install the required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   - Copy `.env.example` to `.env` and fill in any necessary configuration settings.

## Usage

Run the application using the following command:

```bash
python src/main.py
```

You will be prompted to enter a city name. The application will then fetch and display the current temperature, wind speed, and weather conditions for that city.

## API Information

This application uses the Open-Meteo API for geocoding and weather data. Please refer to the [Open-Meteo documentation](https://open-meteo.com/) for more details on the API endpoints and usage limits.

## Error Handling

The application includes error handling for:
- Invalid city names
- API errors
- Network issues

Feel free to contribute to the project by submitting issues or pull requests!