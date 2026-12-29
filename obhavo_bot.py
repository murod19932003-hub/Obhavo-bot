"""Har kuni 07:00 (Samarqand vaqti) da Telegram guruhga ob-havo yuboradi.

O'rnatish:  pip install requests tzdata
Ishga tushirish:  python obhavo_bot.py
Sinov (darhol bir marta yuboradi):  python obhavo_bot.py test
"""
import os
import sys
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests

# --- SOZLAMALAR ---
TOKEN = os.environ.get("TOKEN", "BU_YERGA_BOT_TOKENI")
CHAT_ID = os.environ.get("CHAT_ID", "BU_YERGA_GURUH_ID")
SHAHAR = "Ernazarqo'rg'on (Payariq)"
LAT, LON = 39.844497, 66.925004  # Ernazarqo'rg'on
SOAT, DAQIQA = 7, 0
TZ = ZoneInfo("Asia/Samarkand")


def holat(kod):
    if kod == 0:
        return "☀️ Ochiq"
    if kod in (1, 2, 3):
        return "⛅ Bulutli"
    if kod in (45, 48):
        return "🌫 Tuman"
    if kod in (71, 73, 75, 77, 85, 86):
        return "❄️ Qor"
    if kod >= 95:
        return "⛈ Momaqaldiroq"
    return "🌧 Yomg'ir"


def ob_havo():
    r = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": LAT,
            "longitude": LON,
            "current": "temperature_2m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                     "precipitation_probability_max,wind_speed_10m_max",
            "timezone": "Asia/Samarkand",
            "forecast_days": 1,
        },
        timeout=30,
    )
    r.raise_for_status()
    d = r.json()
    k = d["daily"]
    return (
        f"Xayrli tong! 🌅\n"
        f"{SHAHAR}, {datetime.now(TZ):%d.%m.%Y}\n\n"
        f"{holat(k['weather_code'][0])}\n"
        f"🌡 Hozir: {d['current']['temperature_2m']}°C\n"
        f"🔼 Eng yuqori: {k['temperature_2m_max'][0]}°C\n"
        f"🔽 Eng past: {k['temperature_2m_min'][0]}°C\n"
        f"☔ Yog'ingarchilik ehtimoli: {k['precipitation_probability_max'][0]}%\n"
        f"💨 Shamol: {k['wind_speed_10m_max'][0]} km/soat gacha"
    )


def yuborish():
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": ob_havo()},
        timeout=30,
    )
    r.raise_for_status()


def xavfsiz_yuborish():
    for urinish in range(5):
        try:
            yuborish()
            print("Yuborildi:", datetime.now(TZ))
            return True
        except Exception as e:
            # Token logga chiqib qolmasligi uchun faqat xato turi yoziladi
            print("Xato:", type(e).__name__)
            time.sleep(60)
    return False


def main():
    if "test" in sys.argv:
        sys.exit(0 if xavfsiz_yuborish() else 1)
    while True:
        hozir = datetime.now(TZ)
        keyingi = hozir.replace(hour=SOAT, minute=DAQIQA, second=0, microsecond=0)
        if keyingi <= hozir:
            keyingi += timedelta(days=1)
        print("Keyingi yuborish:", keyingi)
        while datetime.now(TZ) < keyingi:
            time.sleep(20)
        xavfsiz_yuborish()


if __name__ == "__main__":
    main()
