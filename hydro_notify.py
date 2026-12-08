import time
import requests

FIREBASE_SENSORS_URL = "https://smart-hydroponic-iot-default-rtdb.asia-southeast1.firebasedatabase.app/public/sensors.json"
BOT_TOKEN = "9077179721:AAGo5qfiR8beBqEYxOpH7jFurNd9j2Vut0k"
GROUP_CHAT_ID = -5487100761
DASHBOARD_URL = "https://ziggy456.github.io/hydroponic-dashboard/"

POLL_SECONDS = 10
last_signature = None


def send_telegram_group(text: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": GROUP_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "reply_markup": {
            "inline_keyboard": [
                [{"text": "Open Live Dashboard", "url": DASHBOARD_URL}]
            ]
        },
    }
    r = requests.post(url, json=payload, timeout=10)
    r.raise_for_status()


while True:
    try:
        resp = requests.get(FIREBASE_SENSORS_URL, timeout=10)
        resp.raise_for_status()
        data = resp.json() or {}

        water_level = data.get("water_level")
        low_water = data.get("low_water_alert", False)
        ph = data.get("ph")
        ec = data.get("ec")

        sig = (water_level, low_water, ph, ec)
        if sig != last_signature and water_level is not None:
            last_signature = sig
            if low_water:
                msg = (
                    f"⚠️ <b>MYSMART DESA 2.0 — Low Water Alert</b>\n"
                    f"Water Level: <b>{water_level:.1f}%</b> (below threshold)\n"
                    f"pH &amp; EC readings skipped."
                )
            else:
                ph_str = f"{ph:.2f}" if isinstance(ph, (int, float)) else "--"
                ec_str = f"{ec:.2f} mS/cm" if isinstance(ec, (int, float)) else "--"
                msg = (
                    f"🌱 <b>MYSMART DESA 2.0 — Hydroponic Update</b>\n"
                    f"Water Level: <b>{water_level:.1f}%</b>\n"
                    f"pH: <b>{ph_str}</b>\n"
                    f"EC: <b>{ec_str}</b>"
                )
            send_telegram_group(msg)
            print("Sent group alert:", sig)
    except Exception as e:
        print("Notifier error:", e)

    time.sleep(POLL_SECONDS)