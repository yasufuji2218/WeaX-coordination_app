from __future__ import annotations

from typing import Any

import requests
from flask import current_app

from .errors import ConfigurationError, UpstreamServiceError


class WeatherService:
    endpoint = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key.strip()

    def current(self, latitude: float, longitude: float) -> dict[str, Any]:
        if not self.api_key:
            raise ConfigurationError(
                "Weather is not configured for this environment."
            )
        try:
            response = requests.get(
                self.endpoint,
                params={
                    "lat": latitude,
                    "lon": longitude,
                    "appid": self.api_key,
                    "units": "metric",
                    "lang": "ja",
                },
                timeout=8,
            )
            response.raise_for_status()
            payload = response.json()
            weather = payload["weather"][0]
            return {
                "location": payload.get("name", ""),
                "temperature": payload["main"]["temp"],
                "description": weather["description"],
                "condition": weather["main"],
            }
        except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as error:
            current_app.logger.warning(
                "OpenWeather request failed",
                exc_info=error,
            )
            raise UpstreamServiceError(
                "The weather service is temporarily unavailable."
            ) from error
