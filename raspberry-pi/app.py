# Uvoz potrebnih knjižnic
from flask import Flask, request, jsonify, render_template
from datetime import datetime, timezone
import subprocess
import json
import os

# Inicializacija Flask aplikacije
app = Flask(__name__)

# ===============================
# GLOBAL STATE (RAM)
# ===============================

# Zadnji prejeti podatki senzorjev (shranjeni samo v RAM)
latest_data = None

# Pot do datoteke z nastavitvami
SETTINGS_FILE = "/run/gama-settings.json"

# Pot do začasne datoteke s seznamom WiFi omrežij
WIFI_CACHE = "/run/gama-wifi-cache.json"

# ===============================
# POMOŽNE FUNKCIJE
# ===============================

def run(cmd):
    """
    Zažene sistemski ukaz (npr. nmcli, ping, systemctl)
    in vrne rezultat (stdout, stderr, returncode).
    """
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

def load_settings():
    """
    Naloži nastavitve iz datoteke.
    Če datoteka ne obstaja ali pride do napake,
    vrne privzete nastavitve (slovenski jezik).
    """
    if not os.path.exists(SETTINGS_FILE):
        return {"language": "sl"}
    try:
        return json.load(open(SETTINGS_FILE))
    except:
        return {"language": "sl"}

def save_settings(data):
    """
    Shrani nastavitve v JSON datoteko.
    """
    with open(SETTINGS_FILE, "w") as f:
        json.dump(data, f)

# ===============================
# UPORABNIŠKI VMESNIK (UI)
# ===============================

@app.get("/")
def home():
    """
    Vrne glavno HTML stran (index.html).
    """
    return render_template("index.html")

# ===============================
# ESP → RASPBERRY PI
# ===============================

@app.post("/sensors")
def sensors():
    """
    Endpoint, kamor ESP pošilja podatke senzorjev.
    Podatki se shranijo v RAM (latest_data).
    """
    global latest_data

    # Preberi JSON podatke iz zahteve
    data = request.get_json(force=True, silent=True) or {}

    # Shrani zadnje podatke
    latest_data = {
        "temperature": data.get("temperature"),
        "humidity": data.get("humidity"),
        "aqi": data.get("aqi"),
        "tvoc": data.get("tvoc"),
        "eco2": data.get("eco2"),

        # Dodatni senzorji
        "distance_cm": data.get("distance_cm"),
        "light": data.get("light"),

        # Časovni žig v UTC formatu (ISO 8601)
        "ts": datetime.now(timezone.utc)
            .isoformat(timespec="seconds")
            .replace("+00:00", "Z"),
    }

    return jsonify(ok=True)


@app.get("/latest")
def latest():
    """
    Vrne zadnje shranjene podatke senzorjev.
    """
    return jsonify(ok=True, latest=latest_data)

# ===============================
# OMREŽNE INFORMACIJE
# ===============================

@app.get("/netinfo")
def netinfo():
    """
    Preveri:
    - ali je WiFi povezan
    - kateri SSID je aktiven
    - ali internet deluje (ping 1.1.1.1)
    """
    wifi = {"connected": False}
    internet = {"connected": False}

    # Preveri WiFi stanje z nmcli
    try:
        r = run(
            ["/usr/bin/nmcli", "-t", "-f", "ACTIVE,SSID,IP4.ADDRESS", "dev", "wifi"]
        )

        # Preglej vrstice izpisa
        for line in r.stdout.splitlines():
            if line.startswith("yes:"):
                parts = line.split(":")
                wifi = {
                    "connected": True,
                    "ssid": parts[1] if len(parts) > 1 else None,
                    "ip": parts[2].split("/")[0] if len(parts) > 2 else None,
                }
                break
    except Exception as e:
        print("netinfo nmcli error:", e)

    # Preveri internet povezavo z ping
    r = run(["/bin/ping", "-c", "1", "-W", "1", "1.1.1.1"])
    internet["connected"] = (r.returncode == 0)

    return jsonify(ok=True, wifi=wifi, internet=internet)

# ===============================
# WIFI NASTAVITEV (SCAN → HOTSPOT)
# ===============================

@app.post("/api/setup/start")
def start_wifi_setup():
    """
    Skenira razpoložljiva WiFi omrežja,
    shrani seznam v datoteko,
    nato zažene hotspot način.
    """

    # Skeniraj WiFi omrežja
    r = run(["nmcli", "-t", "-f", "SSID,SIGNAL,SECURITY", "dev", "wifi", "list"])
    nets = []

    # Obdelaj izpis
    for line in r.stdout.splitlines():
        if not line:
            continue
        ssid, signal, sec = (line.split(":") + ["", ""])[:3]
        if ssid:
            nets.append({
                "ssid": ssid,
                "signal": signal,
                "security": sec
            })

    # Shrani seznam omrežij v začasno datoteko
    with open(WIFI_CACHE, "w") as f:
        json.dump(nets, f)

    # Zaženi hotspot storitev
    run(["systemctl", "start", "gama-hotspot"])

    return jsonify(ok=True, count=len(nets))

@app.get("/api/setup/networks")
def setup_networks():
    """
    Vrne seznam najdenih WiFi omrežij.
    """
    if not os.path.exists(WIFI_CACHE):
        return jsonify(networks=[])

    return jsonify(networks=json.load(open(WIFI_CACHE)))

@app.post("/api/wifi/connect")
def wifi_connect():
    """
    Poskusi povezati napravo na izbrano WiFi omrežje.
    Če uspe, ustavi hotspot.
    """
    data = request.get_json(force=True)
    ssid = data.get("ssid")
    password = data.get("password")

    if not ssid:
        return jsonify(ok=False, error="Missing SSID")

    # Sestavi nmcli ukaz
    cmd = ["nmcli", "dev", "wifi", "connect", ssid]
    if password:
        cmd += ["password", password]

    r = run(cmd)

    # Če povezava ni uspela, vrni napako
    if r.returncode != 0:
        return jsonify(ok=False, error=r.stderr.strip())

    # Ustavi hotspot, ker smo zdaj povezani
    run(["systemctl", "stop", "gama-hotspot"])

    return jsonify(ok=True)

# ===============================
# NASTAVITVE
# ===============================

@app.get("/api/settings")
def get_settings():
    """
    Vrne trenutno shranjene nastavitve.
    """
    return jsonify(settings=load_settings())

@app.post("/api/settings/language")
def set_language():
    """
    Nastavi jezik aplikacije.
    """
    data = request.get_json(force=True)
    settings = load_settings()

    # Nastavi nov jezik (privzeto sl)
    settings["language"] = data.get("language", "sl")

    save_settings(settings)

    return jsonify(ok=True)

# ===============================
# SISTEMSKE FUNKCIJE
# ===============================

@app.post("/api/reboot")
def reboot():
    """
    Ponovno zažene sistem (Raspberry Pi).
    """
    subprocess.Popen(["sudo", "reboot"])
    return jsonify(ok=True)

@app.get("/health")
def health():
    """
    Health-check endpoint (za preverjanje,
    ali aplikacija teče).
    """
    return jsonify(ok=True)

# ===============================
# ZAGON APLIKACIJE
# ===============================

if __name__ == "__main__":
    # Aplikacija posluša na vseh IP naslovih (0.0.0.0)
    # na portu 5000
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )
