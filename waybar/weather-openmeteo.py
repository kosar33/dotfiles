#!/usr/bin/env python3
"""Open-Meteo weather for Waybar; the user selects the location in fuzzel.

Run without arguments for one Waybar JSON object. Location and cache files stay
private, and errors never print URLs, coordinates or provider response bodies.
Forecast/geocoding data: Open-Meteo, CC BY 4.0 (https://open-meteo.com/).
"""
import argparse
from datetime import datetime
import fcntl
import hashlib
import html
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request

LOCATION = Path.home() / ".config/waybar/open-meteo-location.json"
CACHE = Path.home() / ".cache/waybar-open-meteo/current.json"
TTL = 300
STALE_LIMIT = 6 * 60 * 60
WAYBAR_SIGNAL = 8
ICON_FONT = "Font Awesome 7 Free"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


def read_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, name = tempfile.mkstemp(prefix="." + path.name + "-", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(value, stream, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(name, 0o600)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def location():
    value = read_json(LOCATION)
    if not isinstance(value, dict):
        return None
    lat, lon = value.get("latitude"), value.get("longitude")
    if not number(lat) or not number(lon) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
        return None
    return value


def request_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Waybar-OpenMeteo/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=8) as response:
        data = response.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise ValueError("Oversized response")
    return json.loads(data)


def fetch(place):
    params = dict(latitude=place["latitude"], longitude=place["longitude"],
                  current="temperature_2m,apparent_temperature,weather_code,is_day,relative_humidity_2m,wind_speed_10m",
                  temperature_unit="celsius", wind_speed_unit="ms", timezone="auto", forecast_days=1)
    response = request_json(FORECAST_URL + "?" + urllib.parse.urlencode(params))
    current = response.get("current") if isinstance(response, dict) else None
    if not isinstance(current, dict) or not number(current.get("temperature_2m")):
        raise ValueError("No current temperature")
    return current


def symbol(code, day):
    if code == 0:
        return ("\uf185" if day else "\uf186"), "Ясно", "clear"
    if code in (1, 2):
        return ("\uf6c4" if day else "\uf6c3"), "Переменная облачность", "partly-cloudy"
    if code == 3:
        return "\uf0c2", "Пасмурно", "cloudy"
    if code in (45, 48):
        return "\uf75f", "Туман", "fog"
    if code in (51, 53, 55):
        return "\uf73d", "Морось", "drizzle"
    if code in (56, 57, 66, 67):
        return "\uf2dc", "Ледяные осадки", "freezing"
    if code in (61, 63, 65):
        return "\uf73d", "Дождь", "rain"
    if code in (80, 81, 82):
        return "\uf740", "Ливень", "rain"
    if code in (71, 73, 75, 77, 85, 86):
        return "\uf2dc", "Снег", "snow"
    if code in (95, 96, 99):
        return "\uf0e7", "Гроза", "thunderstorm"
    return "\uf059", "Условия не определены", "unknown"


def icon(glyph):
    return f'<span font_family="{ICON_FONT}" weight="bold">{glyph}</span>'


def display(current, place, fetched_at, stale=False):
    temperature = current.get("temperature_2m")
    if not number(temperature):
        raise ValueError("Invalid cached temperature")
    glyph, description, css = symbol(current.get("weather_code"), current.get("is_day") != 0)
    tooltip = []
    if place.get("label"):
        tooltip.append(html.escape(str(place["label"])))
    tooltip.append(description)
    feels = current.get("apparent_temperature")
    if number(feels):
        tooltip.append(f"Ощущается: {feels:+.0f} °C")
    wind, humidity = current.get("wind_speed_10m"), current.get("relative_humidity_2m")
    if number(wind):
        tooltip.append(f"Ветер: {wind:.1f} м/с")
    if number(humidity):
        tooltip.append(f"Влажность: {humidity:.0f}%")
    tooltip.append("Обновлено: " + datetime.fromtimestamp(fetched_at).strftime("%H:%M"))
    if stale:
        tooltip.append("Нет связи: показаны сохранённые данные")
    tooltip += ["ЛКМ — обновить · ПКМ — выбрать город", "Источник: Open-Meteo · CC BY 4.0"]
    return dict(text=icon(glyph) + f" {round(temperature):+d}°C", tooltip="\n".join(tooltip),
                **{"class": ["weather", css] + (["stale"] if stale else [])})


def render(force=False):
    place = location()
    if place is None:
        return dict(text=icon("\uf3c5") + " Город", tooltip="Выберите город нажатием на модуль.\nИсточник: Open-Meteo", **{"class": ["weather", "unconfigured"]})
    key = hashlib.sha256(json.dumps([place["latitude"], place["longitude"]]).encode()).hexdigest()
    cached = read_json(CACHE)
    if not isinstance(cached, dict) or cached.get("location_key") != key or not number(cached.get("fetched_at")):
        cached = None
    now = time.time()
    age = now - cached["fetched_at"] if cached else float("inf")
    if cached and not 0 <= age <= STALE_LIMIT:
        cached = None
    if cached and age < TTL and not force:
        try:
            return display(cached["current"], place, cached["fetched_at"])
        except (KeyError, ValueError, TypeError):
            cached = None
    try:
        current = fetch(place)
        result = display(current, place, now)
        try:
            write_json(CACHE, dict(location_key=key, fetched_at=now, current=current))
        except OSError:
            pass
        return result
    except Exception:
        if cached:
            try:
                return display(cached["current"], place, cached["fetched_at"], stale=True)
            except (KeyError, ValueError, TypeError):
                pass
        return dict(text=icon("\uf127") + " —", tooltip="Погода недоступна.\nЛКМ — повторить · ПКМ — выбрать город\nИсточник: Open-Meteo", **{"class": ["weather", "error"]})


def menu(prompt, entries=None, message=None):
    command = ["fuzzel", "--dmenu"]
    if entries is None:
        command += ["--prompt-only", prompt]
        data = ""
    else:
        command += ["--prompt", prompt, "--only-match", "--lines", str(min(8, len(entries)))]
        data = "\n".join(entries) + "\n"
    if message:
        command += ["--mesg", message]
    result = subprocess.run(command, input=data, text=True, capture_output=True)
    return result.stdout.strip() if result.returncode == 0 else None


def refresh_waybar():
    for path in Path("/proc").iterdir():
        if not path.name.isdigit():
            continue
        try:
            if path.stat().st_uid != os.getuid():
                continue
            args = (path / "cmdline").read_bytes().split(b"\0")
            if args and Path(os.fsdecode(args[0])).name == "waybar":
                os.kill(int(path.name), signal.SIGRTMIN + WAYBAR_SIGNAL)
        except (OSError, ValueError):
            pass


def configure():
    CACHE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (CACHE.parent / "configure.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        city = menu("Город: ")
        if not city:
            return
        try:
            params = urllib.parse.urlencode(dict(name=city, count=8, language="ru", format="json"))
            response = request_json(GEOCODING_URL + "?" + params)
            results = response.get("results", [])
            choices = {}
            for i, result in enumerate(results, 1):
                lat, lon = result.get("latitude"), result.get("longitude")
                if not number(lat) or not number(lon) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
                    continue
                parts = dict.fromkeys(str(result[key]) for key in ("name", "admin1", "country") if result.get(key))
                label = ", ".join(parts)
                if label:
                    choices[f"{i}. {label}"] = dict(latitude=lat, longitude=lon, label=label)
            if not choices:
                menu("Погода: ", ["Закрыть"], "Город не найден. Попробуйте другое написание.")
                return
            selected = menu("Выберите город: ", list(choices))
            if selected not in choices:
                return
            write_json(LOCATION, choices[selected])
            render(force=True)
            refresh_waybar()
        except Exception:
            menu("Погода: ", ["Закрыть"], "Не удалось получить данные. Проверьте соединение и повторите выбор города.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--configure", action="store_true")
    parser.add_argument("--click", action="store_true")
    args = parser.parse_args()
    if args.configure or (args.click and location() is None):
        configure()
    elif args.click:
        render(force=True)
        refresh_waybar()
    else:
        try:
            result = render()
        except Exception:
            result = dict(text=icon("\uf127") + " —", tooltip="Погода недоступна. Нажмите ПКМ, чтобы выбрать город.", **{"class": ["weather", "error"]})
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
