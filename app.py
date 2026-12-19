from flask import Flask, render_template, jsonify
from dotenv import load_dotenv
import requests
import math
import os

load_dotenv()  # grabs key from .env
KEY = os.getenv("HYPIXEL_API_KEY")

app = Flask(__name__)


# hypixel only takes uuid so we ask mojang for it first
def get_uuid(name):
    r = requests.get(
        f"https://api.mojang.com/users/profiles/minecraft/{name}",
        timeout=10,
    )
    if r.status_code != 200:
        return None
    return r.json()["id"]


# k/d and w/l
def ratio(a, b):
    if b == 0:
        return a
    return round(a / b, 2)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/player/<name>")
def player(name):
    uuid = get_uuid(name)
    if not uuid:
        return jsonify(error="that player doesnt exist"), 404

    r = requests.get(
        "https://api.hypixel.net/v2/player",
        params={"uuid": uuid},
        headers={"API-Key": KEY},
        timeout=10,
    )
    data = r.json()
    if not data.get("success"):
        return jsonify(error=data.get("cause", "smth broke")), 502
    if not data.get("player"):
        return jsonify(error="never joined hypixel"), 404

    p = data["player"]
    stats = p.get("stats", {})
    bw = stats.get("Bedwars", {})
    sw = stats.get("SkyWars", {})

    # formula for network lvl
    level = math.sqrt(2 * p.get("networkExp", 0) + 30625) / 50 - 2.5

    return jsonify(
        name=p.get("displayname", name),
        uuid=uuid,
        level=int(level),
        bw_star=p.get("achievements", {}).get("bedwars_level", 0),
        bw_wins=bw.get("wins_bedwars", 0),
        bw_fkdr=ratio(bw.get("final_kills_bedwars", 0), bw.get("final_deaths_bedwars", 0)),
        bw_beds=bw.get("beds_broken_bedwars", 0),
        sw_wins=sw.get("wins", 0),
        sw_kd=ratio(sw.get("kills", 0), sw.get("deaths", 0)),
    )


if __name__ == "__main__":
    app.run(debug=True)