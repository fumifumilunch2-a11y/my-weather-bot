import discord
from discord import app_commands
import requests
import os
import time
import xml.etree.ElementTree as ET
from flask import Flask
import threading

# 💡 Discordトークンの読み込み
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
    print(f"📡 {client.user.name} がサイバーシステムとしてRender上でオンラインになりました！")

# 🖥️ 超機能統合コマンド： /weather
@client.tree.command(name="weather", description="天気、コロナ、GAFA稼働、地震、トレンドニュースをリアルタイム表示します")
async def weather_command(interaction: discord.Interaction):
    # 応答遅延によるDiscord側のタイムアウト（3秒ルール）を防ぐため、先に保留（考え中）にする
    await interaction.response.defer()

    # --- 1. 名古屋市瑞穂区のお天気情報取得（二重化＆User-Agent対策版） ---
    lat = 35.12
    lon = 136.93
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code&timezone=Asia%2FTokyo"
    
    # 💡 海外サーバーからのブロックを防ぐための「ブラウザのふり」ヘッダー
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    weather_text = "TIMEOUT / ERROR"
    temp = "--"
    humidity = "--"

    # 天気コード変換用共通辞書
    weather_dict = {
        0: "☀️ 快晴 (Clear)",
        1: "🌤️ 晴れ (Mainly Clear)", 2: "⛅ 晴れ時々曇り (Partly Cloudy)", 3: "☁️ 曇り (Overcast)",
        45: "🌫️ 霧 (Fog)", 48: "🌫️ 霧氷 (Depositing Rime Fog)",
        51: "🌧️ 小雨 (Drizzle)", 53: "🌧️ 小雨 (Drizzle)", 55: "🌧️ 小雨 (Drizzle)",
        61: "☔ 雨 (Slight Rain)", 63: "☔ しっかりした雨 (Moderate Rain)", 65: "🌊 激しい大雨 (Heavy Rain)",
        71: "❄️ 軽微な雪 (Slight Snow)", 73: "❄️ 雪 (Moderate Snow)", 75: "❄️ 大雪 (Heavy Snow)",
        80: "🌦️ にわか雨 (Slight Showers)", 81: "🌦️ 強いにわか雨 (Moderate Showers)", 82: "⛈️ 雷雨 (Violent Showers)"
    }

    try:
        print("⚡ [MAIN] Open-Meteo からの天気データ取得を試みます...")
        w_response = requests.get(weather_url, headers=headers, timeout=10)
        
        if w_response.status_code == 200:
            w_data = w_response.json()
            current = w_data["current"]
            temp = current["temperature_2m"]       
            humidity = current["relative_humidity_2m"] 
            code = current["weather_code"]         
            weather_text = weather_dict.get(code, "🌈 不明な大気シグナル")
            print("🟢 [MAIN] Open-Meteo からのデータ取得に成功しました。")
        else:
            raise Exception(f"HTTP Status {w_response.status_code}")

    except Exception as main_error:
        print(f"⚠️ [MAIN ERROR] Open-Meteo が失敗しました: {main_error}")
        print("🔄 [BACKUP] 自動フォールバックを起動。気象庁データ（愛知県）へ切り替えます...")
        
        try:
            # 💡 バックアップ：気象庁公式の地域データ（230000 = 愛知県）
            backup_url = "https://www.jma.go.jp/bosai/forecast/data/forecast/230000.json"
            b_response = requests.get(backup_url, headers=headers, timeout=10)
            
            if b_response.status_code == 200:
                b_data = b_response.json()
                
                # 気象庁のJSONから、愛知県西部（名古屋含むエリア）の「今日（配列0番目）の天気文字列」を取得
                # スペースなどの余分な空白を除去
                raw_weather = b_data[0]["timeSeries"][0]["areas"][0]["weather"]
                area_weather = " ".join(raw_weather.split())
                
                weather_text = f"🌐 {area_weather}"
                temp = "取得不可"
                humidity = "取得不可"
                print("🟢 [BACKUP] 気象庁データからのフォールバック表示に成功しました。")
            else:
                raise Exception(f"Backup HTTP Status {b_response.status_code}")
                
        except Exception as backup_error:
            print(f"🚨 [CRITICAL] バックアップAPIも全滅しました: {backup_error}")
            weather_text = "🛰️ 全通信ルート切断 / ERROR"
            temp = "--"
            humidity = "--"

    # --- 2. 最新コロナ統計情報取得（日本の実データ） ---
    covid_text = "⚠️ コロナ統計データの受信に失敗"
    try:
        covid_url = "https://disease.sh/v3/covid-19/countries/japan?strict=true"
        c_response = requests.get(covid_url, headers=headers, timeout=5)
        if c_response.status_code == 200:
            c_data = c_response.json()
            active_cases = c_data.get("active", 0)
            today_cases = c_data.get("todayCases", 0)
            total_cases = c_data.get("cases", 0)
            
            covid_text = (
                f"・現在治療中   : {active_cases:,} 名\n"
                f"・本日の新規   : +{today_cases:,} 名\n"
                f"・国内累計感染 : {total_cases:,} 名"
            )
    except Exception as e:
        print(f"Covid API Error: {e}")

    # --- 3. GAFA サーバーリアルタイム稼働チェック ---
    gafa_status = []
    targets = {
        "Google   ": "https://www.google.com",
        "Apple     ": "https://www.apple.com",
        "Amazon   ": "https://aws.amazon.com",
        "Microsoft": "https://www.microsoft.com"
    }
    
    for name, target_url in targets.items():
        try:
            start_time = time.time()
            res = requests.head(target_url, headers=headers, timeout=3)
            latency = int((time.time() - start_time) * 1000)
            if res.status_code < 400:
                gafa_status.append(f"  🟢 {name} : ONLINE ({latency:3d}ms)")
            else:
                gafa_status.append(f"  🟡 {name} : UNSTABLE (Status {res.status_code})")
        except Exception:
            gafa_status.append(f"  🔴 {name} : OFFLINE / TIMEOUT")
            
    gafa_text = "\n".join(gafa_status)

    # --- 4. 最新地震情報（直近1件） ---
    earthquake_text = "⚠️ 地震速報データの受信に失敗"
    try:
        eq_url = "https://api.p2pquake.com/v2/history?codes=551&limit=1"
        eq_response = requests.get(eq_url, headers=headers, timeout=5)
        if eq_response.status_code == 200:
            eq_data = eq_response.json()
            if eq_data:
                latest = eq_data[0]
                eq_time = latest.get("earthquake", {}).get("time", "不明")
                eq_place = latest.get("earthquake", {}).get("hypocenter", {}).get("name", "調査中")
                eq_scale = latest.get("earthquake", {}).get("maxScale", -1)
                
                scale_dict = {
                    10: "1", 20: "2", 30: "3", 40: "4",
                    45: "5弱", 50: "5強", 55: "6弱", 60: "6強", 70: "7"
                }
                scale_str = scale_dict.get(eq_scale, "不明")
                
                earthquake_text = (
                    f"・発生時刻 : {eq_time}\n"
                    f"・震源地   : {eq_place}\n"
                    f"・最大震度 : 震度 {scale_str}"
                )
    except Exception as e:
        print(f"Earthquake API Error: {e}")

    # --- 5. 最新トレンドニュース（GoogleニュースRSSから上位3件） ---
    news_list = []
    try:
        news_url = "https://news.google.com/rss?hl=ja&gl=JP&ceid=JP:ja"
        n_response = requests.get(news_url, headers=headers, timeout=5)
        if n_response.status_code == 200:
            root = ET.fromstring(n_response.content)
            items = root.findall(".//item")[:3]
            for i, item in enumerate(items, 1):
                title = item.find("title").text
                if " - " in title:
                    title = title.rsplit(" - ", 1)[0]
                news_list.append(f"{i}. {title}")
        news_text = "\n".join(news_list) if news_list else "⚠️ トレンドニュースが見つかりません"
    except Exception as e:
        print(f"News RSS Error: {e}")
        news_text = "⚠️ トレンドニュースの取得に失敗"

    # --- 6. システムコンソール風デザインの組み立て ---
    reply_msg = (
        f"🤖 **【MULTI-INFORMATION MONITORING SYSTEM】**\n"
        f"```ml\n"
        f"📡 HOST LOCATION : NAGOYA-MIZUHO\n"
        f"--------------------------------------------------\n"
        f"🌤️  CURRENT WEATHER (名古屋市瑞穂区)\n"
        f"  ・現在の天気 : {weather_text}\n"
        f"  ・現在の気温 : {temp} ℃\n"
        f"  ・現在の湿度 : {humidity} %\n"
        f"--------------------------------------------------\n"
        f"🇯🇵  COVID-19 JAPAN STATUS (日本国内最新)\n"
        f"{covid_text}\n"
        f"--------------------------------------------------\n"
        f"⚡  GAFA SERVER STATUS (リアルタイム疎通確認)\n"
        f"{gafa_text}\n"
        f"--------------------------------------------------\n"
        f"🚨  LATEST EARTHQUAKE REPORT (最新地震情報)\n"
        f"{earthquake_text}\n"
        f"--------------------------------------------------\n"
        f"🔥  TOP TREND NEWS (Google News HEADLINE)\n"
        f"{news_text}\n"
        f"--------------------------------------------------\n"
        f"💻  SYSTEM RUNNING ON : Render Cloud (24h Monitoring)```"
    )

    await interaction.followup.send(reply_msg)


# 🌐 ダミーのウェブサーバー（Renderの常時起動を維持するためのFlaskシステム）
app = Flask('')

@app.route('/')
def home():
    return "Cyber Bot Console is Live!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = threading.Thread(target=run)
    t.start()

keep_alive()
client.run(TOKEN)
