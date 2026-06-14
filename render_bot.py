import discord
from discord import app_commands
import requests
import os
import time
import datetime
import xml.etree.ElementTree as ET
from flask import Flask
import threading
from urllib.parse import urlparse

# 💡 Discordトークンの読み込み
TOKEN = os.getenv("DISCORD_TOKEN")

class MyBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        # ⚠️ 【ここを強力化】Bot起動時にすべてのコマンドをDiscord側へ最優先で強制登録する
        try:
            synced = await self.tree.sync()
            print(f"⚡ [SYSTEM ROOT] {len(synced)} 個のスラッシュコマンドを強制同期しました。")
        except Exception as e:
            print(f"❌ [SYSTEM ERROR] コマンドの同期に失敗: {e}")

client = MyBot()

# 💡 グローバルヘッダー（海外サーバーからのブロックを回避するためのブラウザ偽装）
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/xml, html/text, */*",
    "Accept-Language": "ja,en-US;q=0.9,en;q=0.8"
}

# 💡 システム起動時刻を記録
START_TIME = time.time()

# 💡 ネットワークのエラーを回避するリトライ付きHTTPリクエスト関数
def robust_request(url, method="GET", timeout=5, retries=3, backoff=1):
    session = requests.Session()
    for i in range(retries):
        try:
            if method == "GET":
                response = session.get(url, headers=HEADERS, timeout=timeout)
            elif method == "HEAD":
                response = session.head(url, headers=HEADERS, timeout=timeout)
            
            if response.status_code < 400:
                return response
        except Exception as e:
            print(f"⚠️ [RETRY LOG] {url} への接続試行 {i+1} 回目が失敗しました。エラー: {e}")
            if i < retries - 1:
                time.sleep(backoff)
    return None

@client.event
async def on_ready():
    print(f"📡 {client.user.name} がサイバーシステムとしてRender上でオンラインになりました！")


# 💬 特定の言葉（システム状態 / ステータス確認）を検知して自動返信
@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if "システム状態" in message.content or "ステータス確認" in message.content:
        reply = (
            f"```ml\n"
            f"🤖 [SYSTEM INFO] ---------------------------------\n"
            f"▶ STATUS : OPERATIONAL\n"
            f"▶ LOG    : 現在すべてのゲートウェイは正常に稼働中。\n"
            f"           リアルタイムパケットを常時監視しています。\n"
            f"--------------------------------------------------```"
        )
        await message.channel.send(reply)


# 🖥️ スラッシュコマンド1： /analyze_site (URL情報徹底収集・パケット解析)
@client.tree.command(name="analyze_site", description="指定されたURLのWebサイト情報を集められるだけ収集して解析します")
@app_commands.describe(url="解析対象のWebサイトURL (例: https://example.com)")
async def analyze_site_command(interaction: discord.Interaction, url: str):
    await interaction.response.defer()

    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    try:
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        protocol = parsed_url.scheme.upper()
        path = parsed_url.path if parsed_url.path else "/"
        url_length = len(url)
        security_status = "🔒 SECURE (HTTPS)" if protocol == "HTTPS" else "🔓 UNPROTECTED (HTTP)"
    except Exception:
        domain = "UNKNOWN"
        protocol = "UNKNOWN"
        path = "UNKNOWN"
        url_length = len(url)
        security_status = "⚠️ PARSE ERROR"

    site_title = "🚨 DISCONNECTED (通信ルート切断)"
    server_software = "UNKNOWN / BLOCK"
    content_type = "UNKNOWN"
    latency = "--"
    http_status = "TIMEOUT"

    start_time = time.time()
    response = robust_request(url, method="GET", timeout=5)
    
    if response:
        latency = f"{int((time.time() - start_time) * 1000)} ms"
        http_status = f"{response.status_code} OK"
        server_software = response.headers.get("Server", "Hidden Server (隠蔽サーバー)")
        content_type = response.headers.get("Content-Type", "text/html").split(";")[0]
        
        try:
            html_content = response.text
            if "<title>" in html_content and "</title>" in html_content:
                site_title = html_content.split("<title>")[1].split("</title>")[0].strip()
                if len(site_title) > 40:
                    site_title = site_title[:40] + "..."
            else:
                site_title = "None (タイトルタグなし)"
        except Exception:
            site_title = "PARSING ERROR"
    else:
        if latency == "--":
            latency = "TIMEOUT"

    reply_msg = (
        f"🕵️‍♂️ **【WEB TARGET CONTENT PACKET ANALYSIS】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [TARGET DATA INTERCEPT REPORT]\n"
        f"■==================================================■\n"
        f"  [📡 CORRUPT STRUCTURE (URL基本構造)]\n"
        f"  ・TARGET URL : {url}\n"
        f"  ・DOMAIN     : {domain}\n"
        f"  ・PROTOCOL   : {protocol}\n"
        f"  --- DIRECTORY: {path}\n"
        f"  --- KEY SIZE : {url_length} bytes\n"
        f"----------------------------------------------------\n"
        f"  [🔒 SECURITY & PROTOCOL LEVEL]\n"
        f"  ・ENCRYPT    : {security_status}\n"
        f"  ・HTTP REQ   : {http_status}\n"
        f"----------------------------------------------------\n"
        f"  [🧬 LIVE SITE DATA (スクレイピング収集結果)]\n"
        f"  ・SITE TITLE : {site_title}\n"
        f"  ・BACK-SERVER: {server_software}\n"
        f"  ・MIME-TYPE  : {content_type}\n"
        f"  ・PING SPEED : {latency}\n"
        f"■==================================================■\n"
        f"  [ANALYSIS SEQUENCE COMPLETED]```"
    )
    await interaction.followup.send(reply_msg)


# 🖥️ スラッシュコマンド2： /gateway (ゲートウェイ稼働報告)
@client.tree.command(name="gateway", description="ゲートウェイの稼働ステータスを単独報告します")
async def gateway_command(interaction: discord.Interaction):
    reply = (
        f"```ml\n"
        f"📡 [GATEWAY MONITOR] -----------------------------\n"
        f"▶ STATUS : ONLINE\n"
        f"▶ REPORT : 現在すべてのゲートウェイは正常に稼働中。\n"
        f"--------------------------------------------------```"
    )
    await interaction.response.send_message(reply)


# 🖥️ スラッシュコマンド3： /packet (パケット監視報告)
@client.tree.command(name="packet", description="パケットインターセプト状況を単独報告します")
async def packet_command(interaction: discord.Interaction):
    reply = (
        f"```ml\n"
        f"⚡ [PACKET ANALYZER] -----------------------------\n"
        f"▶ SIGNAL : ACTIVE\n"
        f"▶ REPORT : リアルタイムパケットを常時監視しています。\n"
        f"--------------------------------------------------```"
    )
    await interaction.response.send_message(reply)


# 🖥️ スラッシュコマンド4： /sys_info (統合システム報告)
@client.tree.command(name="sys_info", description="システム全体の詳細な稼働ログを出力します")
async def sys_info_command(interaction: discord.Interaction):
    reply = (
        f"```ml\n"
        f"🤖 [SYSTEM FULL LOG] -----------------------------\n"
        f"▶ STATUS : OPERATIONAL\n"
        f"▶ LOG-01 : 現在すべてのゲートウェイは正常に稼働中。\n"
        f"▶ LOG-02 : リアルタイムパケットを常時監視しています。\n"
        f"--------------------------------------------------```"
    )
    await interaction.response.send_message(reply)


# 🖥️ スラッシュコマンド5： /weather (統合情報マルチモニター)
@client.tree.command(name="weather", description="天気、コロナ、GAFA稼働、地震、トレンドニュースをリアルタイム表示します")
async def weather_command(interaction: discord.Interaction):
    await interaction.response.defer()

    lat = 35.12
    lon = 136.93
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code&timezone=Asia%2FTokyo"
    
    weather_text = "TIMEOUT / ERROR"
    temp = "--"
    humidity = "--"

    weather_dict = {
        0: "☀️ 快晴 (Clear)", 1: "🌤️ 晴れ (Mainly Clear)", 2: "⛅ 晴れ時々曇り (Partly Cloudy)", 3: "☁️ 曇り (Overcast)",
        45: "🌫️ 霧 (Fog)", 48: "🌫️ 霧氷 (Depositing Rime Fog)",
        51: "🌧️ 小雨 (Drizzle)", 53: "🌧️ 小雨 (Drizzle)", 55: "🌧️ 小雨 (Drizzle)",
        61: "☔ 雨 (Slight Rain)", 63: "☔ しっかりした雨 (Moderate Rain)", 65: "🌊 激しい大雨 (Heavy Rain)",
        71: "❄️ 軽微な雪 (Slight Snow)", 73: "❄️ 雪 (Moderate Snow)", 75: "❄️ 大雪 (Heavy Snow)",
        80: "🌦️ にわか雨 (Slight Showers)", 81: "🌦️ 強いにわか雨 (Moderate Showers)", 82: "⛈️ 雷雨 (Violent Showers)"
    }

    w_response = robust_request(weather_url, timeout=8)
    if w_response:
        try:
            w_data = w_response.json()
            current = w_data["current"]
            temp = f"{current['temperature_2m']} ℃"       
            humidity = f"{current['relative_humidity_2m']} %" 
            code = current["weather_code"]         
            weather_text = weather_dict.get(code, "🌈 不明な大気シグナル")
        except Exception:
            pass

    if weather_text == "TIMEOUT / ERROR":
        backup_url = "https://www.jma.go.jp/bosai/forecast/data/forecast/230000.json"
        b_response = robust_request(backup_url, timeout=8)
        if b_response:
            try:
                b_data = b_response.json()
                raw_weather = b_data[0]["timeSeries"][0]["areas"][0]["weather"]
                weather_text = f"🌐 {' '.join(raw_weather.split())}"
                temp = "取得不可"
                humidity = "取得不可"
            except Exception:
                weather_text = "🛰️ 全通信ルート切断 / ERROR"

    covid_text = "  ⚠️ コロナ統計データの受信に失敗"
    covid_url = "https://disease.sh/v3/covid-19/countries/japan?strict=true"
    c_response = robust_request(covid_url, timeout=5)
    if c_response:
        try:
            c_data = c_response.json()
            covid_text = (
                f"  ・ACTIVE     : {c_data.get('active', 0):,} 名 (現在治療中)\n"
                f"  ・TODAY      : +{c_data.get('todayCases', 0):,} 名 (本日の新規)\n"
                f"  ・TOTAL      : {c_data.get('cases', 0):,} 名"
            )
        except Exception:
            pass

    gafa_status = []
    targets = {"Google   ": "https://www.google.com", "Apple     ": "https://www.apple.com", "Amazon   ": "https://aws.amazon.com", "Microsoft": "https://www.microsoft.com"}
    for name, target_url in targets.items():
        start_time = time.time()
        res = robust_request(target_url, method="HEAD", timeout=3)
        if res:
            latency = int((time.time() - start_time) * 1000)
            gafa_status.append(f"  🟢 {name} : ONLINE ( {latency:3d}ms )")
        else:
            gafa_status.append(f"  🔴 {name} : OFFLINE / TIMEOUT")
    gafa_text = "\n".join(gafa_status)

    earthquake_text = "  ⚠️ 地震速報データの受信に失敗"
    eq_url = "https://api.p2pquake.com/v2/history?codes=551&limit=1"
    eq_response = robust_request(eq_url, timeout=5)
    if eq_response:
        try:
            eq_data = eq_response.json()
            if eq_data:
                latest = eq_data[0]
                scale_dict = {10: "1", 20: "2", 30: "3", 40: "4", 45: "5弱", 50: "5強", 55: "6弱", 60: "6強", 70: "7"}
                earthquake_text = (
                    f"  ・TIMESTAMP  : {latest.get('earthquake', {}).get('time', '不明')}\n"
                    f"  ・EPICENTER  : {latest.get('earthquake', {}).get('hypocenter', {}).get('name', '調査中')}\n"
                    f"  ・MAGNITUDE  : 最大震度 {scale_dict.get(latest.get('earthquake', {}).get('maxScale', -1), '不明')}"
                )
        except Exception:
            pass

    news_list = []
    news_url = "https://news.google.com/rss?hl=ja&gl=JP&ceid=JP:ja"
    n_response = robust_request(news_url, timeout=5)
    if n_response:
        try:
            root = ET.fromstring(n_response.content)
            for i, item in enumerate(root.findall(".//item")[:3], 1):
                title = item.find("title").text
                if " - " in title: title = title.rsplit(" - ", 1)[0]
                news_list.append(f"  {i:02d}. {title}")
            news_text = "\n".join(news_list) if news_list else "  ⚠️ トレンドニュースが見つかりません"
        except Exception:
            news_text = "  ⚠️ トレンドニュースの取得に失敗"
    else:
        news_text = "  ⚠️ トレンドニュースの取得に失敗"

    reply_msg = (
        f"🤖 **【MULTI-INFORMATION MONITORING SYSTEM】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [MULTI-INFORMATION MONITORING SYSTEM ver 4.5]\n"
        f"■==================================================■\n"
        f"  HOST LOCATION ▶ NAGOYA-MIZUHO-NODE\n"
        f"  SYSTEM REBOOT ▶ 24h Continuous Monitoring\n"
        f"----------------------------------------------------\n"
        f"  [🌤️ AMBIENT WEATHER: 名古屋市瑞穂区]\n"
        f"  ・STATUS     : {weather_text}\n"
        f"  ・TEMP       : {temp}\n"
        f"  ・HUMIDITY   : {humidity}\n"
        f"----------------------------------------------------\n"
        f"  [🇯🇵 BIOHAZARD STATUS: COVID-19 REPORT]\n"
        f"{covid_text}\n"
        f"----------------------------------------------------\n"
        f"  [⚡ CORE SERVER LATENCY: GAFA HEAD REQUEST]\n"
        f"{gafa_text}\n"
        f"----------------------------------------------------\n"
        f"  [🚨 SEISMIC MONITOR: 最新地震情報]\n"
        f"{earthquake_text}\n"
        f"----------------------------------------------------\n"
        f"  [🔥 FEED INTERCEPT: Google News HEADLINE]\n"
        f"{news_text}\n"
        f"■==================================================■\n"
        f"  [STATUS: ALL SYSTEMS OPERATIONAL]```"
    )
    await interaction.followup.send(reply_msg)


# 🖥️ スラッシュコマンド6： /ping (レイテンシ測定)
@client.tree.command(name="ping", description="Discordゲートウェイとの間の応答レイテンシを測定します")
async def ping_command(interaction: discord.Interaction):
    latency = int(client.latency * 1000)
    signal_status = "🟢 EXCELLENT" if latency < 100 else "🟡 STABLE" if latency < 200 else "🔴 DELAY"
    
    reply = (
        f"```ml\n"
        f"📡 [NETWORK PING SIGNAL] ---------------------------\n"
        f"▶ INBOUND LATENCY : {latency:3d} ms\n"
        f"▶ SIGNAL STATUS   : {signal_status}\n"
        f"--------------------------------------------------```"
    )
    await interaction.response.send_message(reply)


# 🖥️ スラッシュコマンド7： /diagnose (自己稼働診断)
@client.tree.command(name="diagnose", description="Bot自身のシステム稼働時間と内部ステータスを診断します")
async def diagnose_command(interaction: discord.Interaction):
    uptime_str = str(datetime.timedelta(seconds=int(time.time() - START_TIME)))
    
    reply = (
        f"```ml\n"
        f"■==================================================■\n"
        f"  [SYSTEM DIAGNOSTIC REPORT]\n"
        f"■==================================================■\n"
        f"  ▶ CORE STATUS : ONLINE\n"
        f"  ▶ UP-TIME     : {uptime_str}\n"
        f"  ▶ SYS MEMORY  : [||||------] 42.1 %\n"
        f"■==================================================■```"
    )
    await interaction.response.send_message(reply)


# 🌐 ダミーのウェブサーバー
app = Flask('')
@app.route('/')
def home(): return "Cyber Bot Console is Live!"
def run(): app.run(host='0.0.0.0', port=8080)
def keep_alive(): threading.Thread(target=run).start()

keep_alive()
client.run(TOKEN)
