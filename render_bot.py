import discord
from discord import app_commands
import requests
import os

# 💡 トークンはRenderの設定画面から安全に読み込むようにしたよ！
TOKEN = os.getenv("DISCORD_TOKEN")

class MyBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

client = MyBot()

@client.event
async def on_ready():
    print(f" {client.user.name} がRender上で起動したよ！")

# 🌤️ お天気コマンド： /weather
@client.tree.command(name="weather", description="現在の名古屋市瑞穂区の最新天気をリアルタイムに教えるよ")
async def weather_command(interaction: discord.Interaction):
    # 返事が遅れてエラーにならないように、先に「考えてるよ」状態にする
    await interaction.response.defer()

    lat = 35.12
    lon = 136.93
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code&timezone=Asia%2FTokyo"

    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        
        current = data["current"]
        temp = current["temperature_2m"]       
        humidity = current["relative_humidity_2m"] 
        code = current["weather_code"]         

        # 天気コードを日本語と絵文字に変換
        weather_dict = {
            0: "☀️ 快晴（お出かけ日和！）",
            1: "🌤️ 晴れ", 2: "⛅ 晴れ時々曇り", 3: "☁️ 曇り",
            45: "🌫️ 霧", 48: "🌫️ 霧",
            51: "🌧️ 小雨", 53: "🌧️ 小雨", 55: "🌧️ 小雨",
            61: "☔ 雨（傘を持っていこう）", 63: "☔ しっかりした雨", 65: "🌊 激しい大雨",
            71: "❄️ 雪", 73: "❄️ 雪", 75: "❄️ 大雪",
            80: "🌦️ にわか雨", 81: "🌦️ 強いにわか雨", 82: "⛈️ 雷雨"
        }
        
        weather_text = weather_dict.get(code, "🌈 謎の天気（外を見てみて！）")

        reply_msg = (
            f"📍 **名古屋市瑞穂区周辺の最新お天気**\n"
            f"------------------------------------\n"
            f"現在の天気： {weather_text}\n"
            f"現在の気温： **{temp}℃**\n"
            f"現在の湿度： **{humidity}%**\n"
            f"------------------------------------\n"
            f"🏠 クラウドサーバー（Render）から24時間配信中！"
        )

    except Exception as e:
        reply_msg = f" 天気情報の取得に失敗しちゃった…（エラー: {e}）"

    await interaction.followup.send(reply_msg)

# 🌐 ダミーのウェブサーバー（Renderが眠らないようにするための罠）
from flask import Flask
import threading

app = Flask('')

@app.route('/')
def home():
    return "Bot is running!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = threading.Thread(target=run)
    t.start()

keep_alive()
client.run(TOKEN)