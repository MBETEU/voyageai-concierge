from typing import Type

import requests
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class CountryInput(BaseModel):
    pays: str = Field(..., description="Nom du pays en anglais (ex: Japan, Italy, Portugal).")


class CountryInfoTool(BaseTool):
    name: str = "Outil Infos Pays"
    description: str = (
        "Récupère des informations pratiques sur un pays à partir de son nom en anglais : "
        "capitale, langues, devise, région et population."
    )
    args_schema: Type[BaseModel] = CountryInput

    def _run(self, pays: str) -> str:
        encoded = requests.utils.quote(pays.strip())
        url = (
            f"https://restcountries.com/v3.1/name/{encoded}"
            "?fields=name,capital,region,subregion,population,languages,currencies"
        )
        try:
            resp = requests.get(url, timeout=15)
        except requests.RequestException as exc:
            return f"Erreur réseau lors de la consultation du pays '{pays}' : {exc}"

        if resp.status_code != 200:
            return f"Impossible de trouver les informations pour le pays '{pays}' (code {resp.status_code})."

        payload = resp.json()
        if not payload:
            return f"Aucune donnée retournée pour '{pays}'."

        data = payload[0]
        capitale = ", ".join(data.get("capital", ["N/A"]))
        region = data.get("region", "N/A")
        subregion = data.get("subregion", "")
        population = f"{data.get('population', 0):,}".replace(",", " ")
        langues = ", ".join(data.get("languages", {}).values()) or "N/A"
        devises = ", ".join(
            f"{v.get('name', '')} ({v.get('symbol', '')})".strip()
            for v in data.get("currencies", {}).values()
        ) or "N/A"

        return (
            f"Pays : {data.get('name', {}).get('common', pays)}\n"
            f"Région : {region} ({subregion})\n"
            f"Capitale : {capitale}\n"
            f"Langues : {langues}\n"
            f"Devises : {devises}\n"
            f"Population : {population}"
        )


class WeatherInput(BaseModel):
    destination: str = Field(..., description="Nom de la ville de destination (ex: Tokyo, Lisbon).")
    pays: str = Field(default="", description="Nom du pays en anglais pour affiner la ville.")


class WeatherForecastTool(BaseTool):
    name: str = "Outil Météo Destination"
    description: str = (
        "Récupère la météo actuelle et les températures prévues pour une ville donnée."
    )
    args_schema: Type[BaseModel] = WeatherInput

    def _run(self, destination: str, pays: str = "") -> str:
        query = f"{destination}, {pays}".strip(", ")
        try:
            geo_resp = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": destination, "count": 5, "language": "en"},
                timeout=15,
            )
        except requests.RequestException as exc:
            return f"Erreur réseau géocodage pour '{query}' : {exc}"

        if geo_resp.status_code != 200:
            return f"Erreur géocodage pour '{query}'."

        results = geo_resp.json().get("results") or []
        if not results:
            return f"Ville introuvable pour la météo : '{query}'."

        place = results[0]
        if pays:
            match = next(
                (r for r in results if pays.lower() in r.get("country", "").lower()),
                None,
            )
            if match:
                place = match

        lat, lon = place["latitude"], place["longitude"]
        try:
            wx_resp = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,weather_code,wind_speed_10m",
                    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
                    "forecast_days": 5,
                    "timezone": "auto",
                },
                timeout=15,
            )
        except requests.RequestException as exc:
            return f"Erreur réseau météo pour '{place.get('name', destination)}' : {exc}"

        if wx_resp.status_code != 200:
            return f"Erreur météo pour '{place.get('name', destination)}'."

        wx = wx_resp.json()
        current = wx.get("current", {})
        daily = wx.get("daily", {})

        lines = [
            f"Localisation : {place.get('name', destination)}, {place.get('country', '')}",
            f"Température actuelle : {current.get('temperature_2m', 'N/A')} °C | Vent : {current.get('wind_speed_10m', 'N/A')} km/h",
            "Prévisions (jusqu'à 5 jours) :",
        ]
        dates = daily.get("time", [])
        tmax = daily.get("temperature_2m_max", [])
        tmin = daily.get("temperature_2m_min", [])
        rain = daily.get("precipitation_sum", [])
        for i in range(min(len(dates), 5)):
            lines.append(
                f"- {dates[i]} : min {tmin[i]} °C / max {tmax[i]} °C, précipitations {rain[i]} mm"
            )
        return "\n".join(lines)