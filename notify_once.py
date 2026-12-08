import os
import json
import requests

FIREBASE_SENSORS_URL = "https://smart-hydroponic-iot-default-rtdb.asia-southeast1.firebasedatabase.app/public/sensors.json"
BOT_TOKEN = os.environ["BOT_TOKEN"]
GROUP_CHAT_ID = -5487100761
DASHBOARD_URL = "https://ziggy456.github.io/hydroponic-dashboard/"
STATE_FILE = ".last_alert_sig.json"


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


def load_last_sig():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_last_sig(sig):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(sig, f)


def main():
    resp = requests.get(FIREBASE_SENSORS_URL, timeout=10)
    resp.raise_for_status()
    data = resp.json() or {}

    water_level = data.get("water_level")
    if water_level is None:
        return

    low_water = bool(data.get("low_water_alert", False))
    ph = data.get("ph")
    ec = data.get("ec")

    sig = {
        "water_level": water_level,
        "low_water": low_water,
        "ph": ph,
        "ec": ec,
    }

    if sig == load_last_sig():
        print("No change since last check.")
        return

    if low_water:
        msg = (
            f"⚠️ <b>MYSMART DESA 2.0 — Low Water Alert</b>\n"
            f"Water Level: <b>{float(water_level):.1f}%</b> (below threshold)\n"
            f"pH &amp; EC readings skipped."
        )
    else:
        ph_str = f"{float(ph):.2f}" if isinstance(ph, (int, float)) else "--"
        ec_str = f"{float(ec):.2f} mS/cm" if isinstance(ec, (int, float)) else "--"
        msg = (
            f"🌱 <b>MYSMART DESA 2.0 — Hydroponic Update</b>\n"
            f"Water Level: <b>{float(water_level):.1f}%</b>\n"
            f"pH: <b>{ph_str}</b>\n"
            f"EC: <b>{ec_str}</b>"
        )

    send_telegram_group(msg)
    save_last_sig(sig)
    print("Sent Telegram group notification:", sig)


if __name__ == "__main__":
    main()