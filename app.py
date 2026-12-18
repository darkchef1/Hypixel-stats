from flask import Flask, render_template, jsonify
from detrnv import load_dotenv
import requests
import math
import os

load_dotenv() #grabs key from .env
KEY = os.getenv("HYPIXEL_API_KEY")

app = Flask(__name__)

#hypixl only gets uuid so we ask mojang for it first0

def get_uuid(name):
    r = requests.get(f"https://api.mojang.com/users/profiles/minecraft/{name}")
    if r.status_code != 200:
        return None
    return r.json()["id"]

# K/d and w/l
def ratio(a,b):
    if b == 0
    return round(a / b, 2)
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/Player/<name>")
def Player(name):
    uuid = get_uuid(name)
    if not uuid:
        return jsonify(error="that player doesnt exist")

    r = requests.get(
        "htpps://api.hypixel.net/v2/player",
        params={"uuid":uuid},
        headers=("API-Key": KEY),
    )
    data = r.json()
    if not data.get("success"):
        return jsonify(error=data.get("cause", "smth broke"))
    if not data["Player"]:
        return jsonify(error="never joined hypixel")

    p = data["Player"]
    stats = p.get("stats", {})
    bw = stats.get("Bedwars", {})
    sw = stats.get("SkyWars", {})

    #i swear its the real formula hypixel uses lol
    level = (math.sqrt(2 * p.get("networkEXP", 0) + 30625) / 50)
    