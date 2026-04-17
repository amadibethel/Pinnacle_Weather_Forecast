import tkinter as tk
from tkinter import messagebox
import requests


APP_TITLE = "Weather Forecast App"


class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("720x560")
        self.root.minsize(680, 520)
        self.root.configure(bg="#eef4fb")

        self.latitude = None
        self.longitude = None
        self.detected_city = None
        self.detected_country = None

        self.build_ui()
        self.detect_location_and_load_weather()

    def build_ui(self):
        title = tk.Label(
            self.root,
            text="Real-Time Weather Forecast",
            font=("Arial", 22, "bold"),
            bg="#eef4fb",
            fg="#1f3b5b"
        )
        title.pack(pady=15)

        search_frame = tk.Frame(self.root, bg="#eef4fb")
        search_frame.pack(pady=8)

        self.city_entry = tk.Entry(search_frame, width=35, font=("Arial", 12))
        self.city_entry.grid(row=0, column=0, padx=8)

        search_btn = tk.Button(
            search_frame,
            text="Search City",
            font=("Arial", 11, "bold"),
            command=self.search_city_weather,
            bg="#2f80ed",
            fg="white",
            relief="flat",
            padx=12,
            pady=6
        )
        search_btn.grid(row=0, column=1, padx=6)

        current_btn = tk.Button(
            search_frame,
            text="Use My Location",
            font=("Arial", 11, "bold"),
            command=self.detect_location_and_load_weather,
            bg="#27ae60",
            fg="white",
            relief="flat",
            padx=12,
            pady=6
        )
        current_btn.grid(row=0, column=2, padx=6)

        self.location_label = tk.Label(
            self.root,
            text="Detecting location...",
            font=("Arial", 13, "bold"),
            bg="#eef4fb",
            fg="#2d3436"
        )
        self.location_label.pack(pady=10)

        current_frame = tk.Frame(self.root, bg="white", bd=1, relief="solid")
        current_frame.pack(fill="x", padx=20, pady=10)

        self.current_weather_label = tk.Label(
            current_frame,
            text="Current weather will appear here.",
            font=("Arial", 12),
            bg="white",
            fg="#2d3436",
            justify="left",
            anchor="w",
            padx=15,
            pady=15
        )
        self.current_weather_label.pack(fill="x")

        forecast_title = tk.Label(
            self.root,
            text="3-Day Forecast",
            font=("Arial", 16, "bold"),
            bg="#eef4fb",
            fg="#1f3b5b"
        )
        forecast_title.pack(pady=(12, 6))

        forecast_frame = tk.Frame(self.root, bg="#eef4fb")
        forecast_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.forecast_cards = []
        for _ in range(3):
            card = tk.Label(
                forecast_frame,
                text="",
                font=("Arial", 11),
                bg="white",
                fg="#2d3436",
                bd=1,
                relief="solid",
                justify="left",
                anchor="nw",
                padx=12,
                pady=12,
                width=22,
                height=10
            )
            card.pack(side="left", expand=True, fill="both", padx=8)
            self.forecast_cards.append(card)

        self.status_label = tk.Label(
            self.root,
            text="Ready.",
            font=("Arial", 10),
            bg="#eef4fb",
            fg="#636e72"
        )
        self.status_label.pack(pady=8)

    def set_status(self, text):
        self.status_label.config(text=text)
        self.root.update_idletasks()

    def detect_location_and_load_weather(self):
        self.set_status("Detecting your location...")

        try:
            response = requests.get("http://ip-api.com/json/", timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get("status") != "success":
                raise ValueError("Could not detect location.")

            self.latitude = data.get("lat")
            self.longitude = data.get("lon")
            self.detected_city = data.get("city", "Unknown City")
            self.detected_country = data.get("country", "Unknown Country")

            self.location_label.config(
                text=f"Detected Location: {self.detected_city}, {self.detected_country}"
            )

            self.fetch_weather(self.latitude, self.longitude, self.detected_city, self.detected_country)

        except Exception as exc:
            self.set_status("Location detection failed.")
            messagebox.showerror("Location Error", f"Could not detect your location.\n\n{exc}")

    def search_city_weather(self):
        city_name = self.city_entry.get().strip()
        if not city_name:
            messagebox.showwarning("Input Required", "Please enter a city name.")
            return

        self.set_status(f"Searching weather for {city_name}...")

        try:
            geocode_url = "https://geocoding-api.open-meteo.com/v1/search"
            params = {
                "name": city_name,
                "count": 1,
                "language": "en",
                "format": "json"
            }

            response = requests.get(geocode_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            results = data.get("results")
            if not results:
                messagebox.showinfo("Not Found", f"No location found for '{city_name}'.")
                self.set_status("City not found.")
                return

            result = results[0]
            lat = result["latitude"]
            lon = result["longitude"]
            city = result["name"]
            country = result.get("country", "Unknown Country")

            self.location_label.config(text=f"Selected Location: {city}, {country}")
            self.fetch_weather(lat, lon, city, country)

        except Exception as exc:
            self.set_status("City search failed.")
            messagebox.showerror("Search Error", f"Could not fetch city weather.\n\n{exc}")

    def fetch_weather(self, latitude, longitude, city, country):
        self.set_status("Fetching weather data...")

        try:
            weather_url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": [
                    "temperature_2m",
                    "relative_humidity_2m",
                    "apparent_temperature",
                    "is_day",
                    "precipitation",
                    "weather_code",
                    "wind_speed_10m"
                ],
                "daily": [
                    "weather_code",
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_probability_max"
                ],
                "timezone": "auto",
                "forecast_days": 3
            }

            response = requests.get(weather_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            current = data.get("current", {})
            daily = data.get("daily", {})

            current_weather_text = (
                f"Location: {city}, {country}\n"
                f"Temperature: {current.get('temperature_2m', 'N/A')}°C\n"
                f"Feels Like: {current.get('apparent_temperature', 'N/A')}°C\n"
                f"Humidity: {current.get('relative_humidity_2m', 'N/A')}%\n"
                f"Wind Speed: {current.get('wind_speed_10m', 'N/A')} km/h\n"
                f"Precipitation: {current.get('precipitation', 'N/A')} mm\n"
                f"Condition: {self.get_weather_description(current.get('weather_code'))}"
            )

            self.current_weather_label.config(text=current_weather_text)

            dates = daily.get("time", [])
            max_temps = daily.get("temperature_2m_max", [])
            min_temps = daily.get("temperature_2m_min", [])
            rain_probs = daily.get("precipitation_probability_max", [])
            codes = daily.get("weather_code", [])

            for i, card in enumerate(self.forecast_cards):
                if i < len(dates):
                    card_text = (
                        f"Date: {dates[i]}\n\n"
                        f"Condition: {self.get_weather_description(codes[i] if i < len(codes) else None)}\n"
                        f"Max Temp: {max_temps[i] if i < len(max_temps) else 'N/A'}°C\n"
                        f"Min Temp: {min_temps[i] if i < len(min_temps) else 'N/A'}°C\n"
                        f"Rain Chance: {rain_probs[i] if i < len(rain_probs) else 'N/A'}%"
                    )
                else:
                    card_text = "No forecast data available."
                card.config(text=card_text)

            self.set_status("Weather loaded successfully.")

        except Exception as exc:
            self.set_status("Weather fetch failed.")
            messagebox.showerror("Weather Error", f"Could not retrieve weather data.\n\n{exc}")

    @staticmethod
    def get_weather_description(code):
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
            99: "Thunderstorm with heavy hail"
        }
        return weather_codes.get(code, "Unknown weather condition")


def main():
    root = tk.Tk()
    WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
