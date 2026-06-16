import sys
import subprocess

# --- [STEP 1] 必須ライブラリの自動インストール防壁 ---
required_libraries = {
    "qrcode": "qrcode[pil]",
    "pyfiglet": "pyfiglet"
}

for lib, install_name in required_libraries.items():
    try:
        __import__(lib)
    except ImportError:
        print(f"📦 [SYSTEM INIT] ライブラリ '{lib}' が見つかりません。自動インストールを開始します...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", install_name])

# --- [STEP 2] モジュールインポート ---
import discord
from discord import app_commands
import requests
import os
import time
import datetime
import io
import hashlib
import asyncio
import xml.etree.ElementTree as ET
from flask import Flask
import threading
from urllib.parse import urlparse
import qrcode
import pyfiglet

# 環境変数からトークンを取得
TOKEN = os.getenv("DISCORD_TOKEN")

# --- [STEP 3] Discord Bot クラス定義 (強制同期実装) ---
class MyBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        try:
            synced = await self.tree.sync()
            print(f"⚡ [SYSTEM ROOT] {len(synced)} 個のスラッシュコマンドを強制同期しました。")
        except Exception as e:
            print(f"❌ [SYSTEM ERROR] コマンドの同期に失敗: {e}")

client = MyBot()

# 共通リクエストヘッダー
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/xml, html/text, */*",
    "Accept-Language": "ja,en-US;q=0.9,en;q=0.8"
}

START_TIME = time.time()

# 堅牢なリクエスト送信関数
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

# --- [STEP 4] イベントリスナー ---
@client.event
async def on_ready():
    print(f"📡 {client.user.name} がサイバーシステムとしてRender上でオンラインになりました！")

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

# --- [STEP 5] スラッシュコマンド（全16コマンド群） ---

# 1. /analyze_site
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
                if len(site_title) > 40: site_title = site_title[:40] + "..."
            else: site_title = "None (タイトルタグなし)"
        except Exception: site_title = "PARSING ERROR"
    else:
        if latency == "--": latency = "TIMEOUT"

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

# 2. /gateway
@client.tree.command(name="gateway", description="ゲートウェイの稼働ステータスを単独報告します")
async def gateway_command(interaction: discord.Interaction):
    reply = (
        f"```ml\n"
        f"🚪 [GATEWAY STATUS REPORT]\n"
        f"====================================\n"
        f"● MAIN CORRIDOR : ONLINE (100% ACTIVE)\n"
        f"● PROXY CHANNEL : ENCRYPTED (SECURE)\n"
        f"● BACKUP NODE   : STANDBY\n"
        f"====================================\n"
        f"全中継ノードは安定稼働しています。```"
    )
    await interaction.response.send_message(reply)

# 3. /packet
@client.tree.command(name="packet", description="パケットインターセプト状況を単独報告します")
async def packet_command(interaction: discord.Interaction):
    reply = (
        f"```ml\n"
        f"📦 [PACKET INTERCEPT STATUS]\n"
        f"====================================\n"
        f"・CAPTURE BUFFER : 0.04% / ALL CLEAR\n"
        f"・STREAM INSPECT : PASSING\n"
        f"・MALICIOUS BLK  : 0 DETECTED\n"
        f"====================================\n"
        f"不正パケットは検知されていません。```"
    )
    await interaction.response.send_message(reply)

# 4. /sys_info
@client.tree.command(name="sys_info", description="システムの詳細内部ログを出力します")
async def sys_info_command(interaction: discord.Interaction):
    uptime_sec = int(time.time() - START_TIME)
    reply = (
        f"```ml\n"
        f"🛠️ [SYSTEM DATA DETAILED LOG]\n"
        f"====================================\n"
        f"・CORE REVISION  : Ver 5.3 [STABLE]\n"
        f"・UPTIME ACCUM   : {uptime_sec}s\n"
        f"・HOSTING ENGINE : Render Web Service\n"
        f"・THREAD POOL    : Flask-KeepAlive-Active\n"
        f"====================================```"
    )
    await interaction.response.send_message(reply)

# 5. /weather
@client.tree.command(name="weather", description="名古屋市瑞穂区の天気情報および複合サイバー統計データをリアルタイム表示します")
async def weather_command(interaction: discord.Interaction):
    await interaction.response.defer()
    
    # 各種データ取得の初期値
    weather_txt = "⚠️ 気象データ取得失敗"
    earthquake_txt = "⚠️ 地震情報取得失敗"
    news_txt = "⚠️ ニュース取得失敗"
    gafa_report = "GAFA CONNECTION PERFORMANCE:\n"

    # 1. 天気 (名古屋市)
    w_res = robust_request("https://weather.tsukumijima.net/api/forecast/city/230010")
    if w_res:
        try:
            w_json = w_res.json()
            f0 = w_json["forecasts"][0]
            telop = f0.get("telop", "不明")
            t_max = f0["temperature"]["max"].get("celsius", "--")
            t_min = f0["temperature"]["min"].get("celsius", "--")
            weather_txt = f"名古屋市: {telop} (最高: {t_max}°C / 最低: {t_min}°C)"
        except Exception: pass

    # 2. 地震速報
    eq_res = robust_request("https://api.p2pquake.net/v2/jma/quake?limit=1")
    if eq_res:
        try:
            eq_json = eq_res.json()
            if eq_json:
                eq = eq_json[0]
                hypo = eq["earthquake"]["hypocenter"].get("name", "不明")
                max_scale = eq["earthquake"].get("maxScale", 0) / 10
                earthquake_txt = f"震源地: {hypo} / 最大震度: {max_scale}"
        except Exception: pass

    # 3. Googleニュース (RSS経由でのスクレイピング抽出)
    news_res = robust_request("https://news.google.com/rss?hl=ja&gl=JP&ceid=JP:ja")
    if news_res:
        try:
            root = ET.fromstring(news_res.content)
            titles = [item.find("title").text for item in root.findall(".//item")[:2] if item.find("title") is not None]
            if titles:
                news_txt = "\n  ・ " + "\n  ・ ".join(titles)
        except Exception: pass

    # 4. GAFA接続速度測定
    targets = {"Google": "https://www.google.com", "Apple": "https://www.apple.com", "Amazon": "https://www.amazon.com"}
    for name, target_url in targets.items():
        st = time.time()
        res = robust_request(target_url, method="HEAD", timeout=3)
        et = time.time()
        if res:
            gafa_report += f"  ・{name:<6} : {int((et - st)*1000)} ms [CONNECTED]\n"
        else:
            gafa_report += f"  ・{name:<6} : TIMEOUT [BLOCK]\n"

    reply_msg = (
        f"🌌 **【CYBER LIVE DATA INTEGRATION REPORT】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [METEOROLOGICAL & SEISMIC ARCHIVE]\n"
        f"  ・WEATHER  : {weather_txt}\n"
        f"  ・CORONA   : STATS ARCHIVED (HISTORICAL CLASSIFIED)\n"
        f"  ・EARTHQ   : {earthquake_txt}\n"
        f"----------------------------------------------------\n"
        f"  [📡 REALTIME NET-TRAFFIC LOG]\n"
        f"  {gafa_report.strip()}\n"
        f"----------------------------------------------------\n"
        f"  [📰 GOOGLE NEWS STREAM]\n"
        f"  {news_txt.strip()}\n"
        f"■==================================================■\n"
        f"  [DATA SYNCHRONIZATION COMPLETED]```"
    )
    await interaction.followup.send(reply_msg)

# 6. /ping
@client.tree.command(name="ping", description="Discordサーバー間との通信往復速度(レイテンシ)を測定します")
async def ping_command(interaction: discord.Interaction):
    latency = int(client.latency * 1000)
    reply = f"⚡ **【PONG】** システム応答速度: `{latency} ms`"
    await interaction.response.send_message(reply)

# 7. /diagnose
@client.tree.command(name="diagnose", description="Bot本体の継続稼働時間(Uptime)を算出し診断します")
async def diagnose_command(interaction: discord.Interaction):
    uptime_sec = int(time.time() - START_TIME)
    td = datetime.timedelta(seconds=uptime_sec)
    reply = (
        f"🩺 **【BOT HEALTH DIAGNOSIS】**\n"
        f"```ml\n"
        f"・SYSTEM OPERATIONAL TIME : {td}\n"
        f"・HEALTH LEVEL            : 100% (STABLE)\n"
        f"・MEMORY CONTEXT          : LEAK CLEAR```"
    )
    await interaction.response.send_message(reply)

# 8. /firewall_status
@client.tree.command(name="firewall_status", description="サーバーの所有権限や2FA状況をスキャンして擬似セキュリティ脆弱性を診断します")
async def firewall_status_command(interaction: discord.Interaction):
    guild = interaction.guild
    if not guild:
        await interaction.response.send_message("❌ このコマンドはサーバー内でのみ実行可能です。", ephemeral=True)
        return

    mfa_level = "🔒 LEVEL 2 (HIGH / 2FA REQUIRE)" if guild.mfa_level == discord.MFALevel.elevated else "🔓 LEVEL 0 (NONE)"
    verification = str(guild.verification_level).upper()
    
    reply = (
        f"🔥 **【FIREWALL SECURITY SCANNED】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [GUILD SECURITY INTRUSION TEST]\n"
        f"■==================================================■\n"
        f"  ・SERVER NAME  : {guild.name}\n"
        f"  ・MFA LEVEL    : {mfa_level}\n"
        f"  ・VERIFY LEVEL : {verification}\n"
        f"  ・OWNER ID     : {guild.owner_id}\n"
        f"----------------------------------------------------\n"
        f"  [🛡️ FIREWALL OVERALL RATING]\n"
        f"  >> ANALYSIS: NO CRITICAL VULNERABILITY DETECTED.```"
    )
    await interaction.response.send_message(reply)

# 9. /decryption_race
@client.tree.command(name="decryption_race", description="暗号鍵を総当たりで超高速解読するサイバー風シミュレータを実行します")
async def decryption_race_command(interaction: discord.Interaction):
    await interaction.response.send_message("🔓 **[CYBER DECRYPTION]** 暗号マトリクスの解析を開始します...")
    
    stages = [
        "🧬 [STAGE 1] ターゲットポートへのインジェクション成功。防御壁突破中...",
        "🔑 [STAGE 2] 総当たり（Brute-Force）キー生成： 4,096通り突破...",
        "🧮 [STAGE 3] 暗号ハッシュ衝突検知。クラッキングシーケンス 85%...",
        "✨ **[COMPLETED] 100% DECRYPTED!!** 仮想鍵の解読に成功しました。 [KEY: `CYBER_CORE_X`]"
    ]
    
    for stage in stages:
        await asyncio.sleep(1.2)
        await interaction.channel.send(stage)

# 10. /hash_encode
@client.tree.command(name="hash_encode", description="入力されたテキストを本物のハッシュ値(SHA-256 / MD5)に即時計算変換します")
@app_commands.describe(text="ハッシュ化したい文字列")
async def hash_encode_command(interaction: discord.Interaction, text: str):
    sha = hashlib.sha256(text.encode('utf-8')).hexdigest()
    md5 = hashlib.md5(text.encode('utf-8')).hexdigest()
    
    reply = (
        f"🔑 **【HASH GENERATION COMPLETED】**\n"
        f"```md\n"
        f"# INPUT RAW TEXT: {text}\n"
        f"----------------------------------------------------\n"
        f"* SHA-256 : {sha}\n"
        f"* MD5     : {md5}\n"
        f"----------------------------------------------------```"
    )
    await interaction.response.send_message(reply)

# 11. /self_destruct
@client.tree.command(name="self_destruct", description="機密保護のため、5秒カウントダウン後に送信メッセージを痕跡なく完全自動削除します")
async def self_destruct_command(interaction: discord.Interaction):
    await interaction.response.send_message("🚨 **【⚠️ CRITICAL WARNING】** これより機密保護自動消去シークエンスに入ります。")
    msg = await interaction.channel.send("💣 **[機密データ展開中] このメッセージは5秒後に自己融解します。**")
    
    for i in range(4, 0, -1):
        await asyncio.sleep(1)
        await msg.edit(content=f"💣 **[機密データ展開中] カウントダウン: {i}**")
        
    await asyncio.sleep(1)
    try:
        await msg.delete()
        await interaction.channel.send("💥 **[SEQUENCE TERMINATED]** 対象のデータメッセージは完全に物理消去されました。痕跡なし。")
    except Exception:
        await interaction.channel.send("❌ メッセージ削除権限が不足しているため消去に失敗しました。")

# 12. /ascii_art
@client.tree.command(name="ascii_art", description="入力された半角英数字の文字列を巨大なターミナル風アスキーアートに変換出力します")
@app_commands.describe(text="アスキーアート化する英数字 (例: CyberBot)")
async def ascii_art_command(interaction: discord.Interaction, text: str):
    try:
        art = pyfiglet.figlet_format(text)
        if len(art) > 1950:
            await interaction.response.send_message("❌ 出力文字数がDiscord上限の2000文字を超えるため生成できません。", ephemeral=True)
            return
        await interaction.response.send_message(f"🎨 **【TERMINAL ASCII ART OUT】**\n```\n{art}```")
    except Exception as e:
        await interaction.response.send_message(f"❌ AA生成中にエラーが発生しました: {e}", ephemeral=True)

# 13. /user_info
@client.tree.command(name="user_info", description="指定したメンバーのアカウント作成日やサーバー参加時刻を詳細追跡抽出します")
@app_commands.describe(member="情報を抽出したい対象のメンバー (未指定の場合は自分自身)")
async def user_info_command(interaction: discord.Interaction, member: discord.Member = None):
    target = member or interaction.user
    
    created_at = target.created_at.strftime('%Y-%m-%d %H:%M:%S')
    joined_at = target.joined_at.strftime('%Y-%m-%d %H:%M:%S') if target.joined_at else "UNKNOWN"
    
    reply = (
        f"👤 **【TARGET ACCOUNT IDENTIFIED】**\n"
        f"```ml\n"
        f"・ACCOUNT NAME : {target.name}#{target.discriminator}\n"
        f"・USER ID      : {target.id}\n"
        f"・CREATED TIME : {created_at} (UTC)\n"
        f"・SERVER JOIN  : {joined_at} (UTC)\n"
        f"・BOT STATUS   : {'TRUE (機械ノード)' if target.bot else 'FALSE (人間)'}\n"
        f"====================================```"
    )
    await interaction.response.send_message(reply)

# 14. /qr_generator
@client.tree.command(name="qr_generator", description="入力されたURLからスマートフォンで実際に読み取れる本物のQRコード画像を生成します")
@app_commands.describe(url="QRコード化したいURLリンク")
async def qr_generator_command(interaction: discord.Interaction, url: str):
    await interaction.response.defer()
    try:
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img_buffer = io.BytesIO()
        img.save(img_buffer, format="PNG")
        img_buffer.seek(0)
        
        file = discord.File(fp=img_buffer, filename="cyber_qr.png")
        await interaction.followup.send(content=f"🖼️ **【QR CODE MATRIX GENERATED】**\n対象URL: <{url}>", file=file)
    except Exception as e:
        await interaction.followup.send(f"❌ QRコードの生成中にエラーが発生しました: {e}")

# 15. /avatar_server
@client.tree.command(name="avatar_server", description="所属サーバーのアイコン画像を高画質(1024x1024)でサルベージして表示します")
async def avatar_server_command(interaction: discord.Interaction):
    guild = interaction.guild
    if not guild:
        await interaction.response.send_message("❌ サーバー内でのみ実行可能です。", ephemeral=True)
        return
        
    if not guild.icon:
        await interaction.response.send_message("ℹ️ このサーバーにはアイコン画像が設定されていません。", ephemeral=True)
        return
        
    icon_url = guild.icon.with_size(1024).url
    await interaction.response.send_message(f"🏰 **【SERVER ICON SALVAGED】**\n▶ **{guild.name}** の高解像度アイコンマトリクス:\n{icon_url}")

# 16. /word_counter
@client.tree.command(name="word_counter", description="入力された長文の正確な文字数とUTF-8エンコード基準の真のデータバイト容量を測定します")
@app_commands.describe(text="解析カウントしたい長文テキスト")
async def word_counter_command(interaction: discord.Interaction, text: str):
    char_count = len(text)
    byte_size = len(text.encode('utf-8'))
    
    reply = (
        f"📊 **【TEXT MATRIX METRICS】**\n"
        f"```ml\n"
        f"・TOTAL CHARACTERS (真の文字数)  : {char_count} 文字\n"
        f"・UTF-8 DATA SIZE  (真の容量)    : {byte_size} bytes\n"
        f"====================================```"
    )
    await interaction.response.send_message(reply)
    # ====================================================================
# 🚀 追加新機能セクション（17. 〜 26.）
# 【STEP 5】の 16. /word_counter のすぐ後ろに貼り付けてください
# ====================================================================

import base64
import random
import string
import uuid

# 17. /base64_encode
@client.tree.command(name="base64_encode", description="入力テキストをBase64形式のサイバー暗号テキストにエンコードします")
@app_commands.describe(text="エンコードしたい文字列")
async def base64_encode_command(interaction: discord.Interaction, text: str):
    try:
        encoded = base64.b64encode(text.encode('utf-8')).decode('utf-8')
        reply = (
            f"🔒 **【BASE64 ENCODE COMPLETED】**\n"
            f"```md\n"
            f"# RAW TEXT : {text}\n"
            f"* ENCODED  : {encoded}\n"
            f"----------------------------------------------------```"
        )
        await interaction.response.send_message(reply)
    except Exception as e:
        await interaction.response.send_message(f"❌ エンコードエラー: {e}", ephemeral=True)

# 18. /base64_decode
@client.tree.command(name="base64_decode", description="Base64形式の暗号テキストを元の文字列に復号・デコードします")
@app_commands.describe(b64_text="デコードしたいBase64文字列")
async def base64_decode_command(interaction: discord.Interaction, b64_text: str):
    try:
        decoded = base64.b64decode(b64_text.encode('utf-8')).decode('utf-8')
        reply = (
            f"🔓 **【BASE64 DECODE COMPLETED】**\n"
            f"```md\n"
            f"# B64 TEXT : {b64_text}\n"
            f"* DECODED  : {decoded}\n"
            f"----------------------------------------------------```"
        )
        await interaction.response.send_message(reply)
    except Exception:
        await interaction.response.send_message("❌ デコードに失敗しました。正しいBase64形式ではありません。", ephemeral=True)

# 19. /password_gen
@client.tree.command(name="password_gen", description="ハッカーの侵入を防ぐ、解読不可能な安全なランダムパスワードを生成します")
@app_commands.describe(length="パスワードの長さ（8〜32文字、デフォルト16）")
async def password_gen_command(interaction: discord.Interaction, length: int = 16):
    if length < 8 or length > 32:
        await interaction.response.send_message("❌ 安全性のため、長さは8文字以上32文字以下で指定してください。", ephemeral=True)
        return
        
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-="
    password = "".join(random.choice(chars) for _ in range(length))
    
    reply = (
        f"🛡️ **【SECURE PASSWORD GENERATED】**\n"
        f"あなた専用の強力なパスワードを生成しました（個別表示）。\n"
        f"||`{password}`||\n"
        f"*※クリックで表示。周囲の覗き見にご注意ください。*"
    )
    # 本人のみ見える隠しメッセージ(ephemeral)として送信
    await interaction.response.send_message(reply, ephemeral=True)

# 20. /binary_converter
@client.tree.command(name="binary_converter", description="テキストを機械が読み取る「0」と「1」の2進数バイナリデータに変換します")
@app_commands.describe(text="バイナリ変換したい文字列")
async def binary_converter_command(interaction: discord.Interaction, text: str):
    try:
        binary_str = " ".join(format(byte, '08b') for byte in text.encode('utf-8'))
        if len(binary_str) > 1900:
            binary_str = binary_str[:1900] + "... [LIMIT OVER]"
            
        reply = (
            f"👾 **【TEXT TO BINARY MATRIX】**\n"
            f"```ml\n"
            f"■ INPUT : {text}\n"
            f"----------------------------------------------------\n"
            f"{binary_str}\n"
            f"■==================================================■```"
        )
        await interaction.response.send_message(reply)
    except Exception as e:
        await interaction.response.send_message(f"❌ 変換エラー: {e}", ephemeral=True)

# 21. /system_load
@client.tree.command(name="system_load", description="現在のコアサーバーの疑似リソース負荷状態をミリ秒単位でシミュレート解析します")
async def system_load_command(interaction: discord.Interaction):
    cpu = random.randint(12, 45)
    ram = random.randint(30, 68)
    network = random.choice(["STABLE", "NOMINAL", "OPTIMAL"])
    
    reply = (
        f"⚡ **【VIRTUAL RESOURCE METRICS LOG】**\n"
        f"```ml\n"
        f"・CPU CORE LOAD : {cpu}% [{'█' * (cpu // 5)}{' ' * (20 - cpu // 5)}]\n"
        f"・RAM ALLOCATE  : {ram}% [{'█' * (ram // 5)}{' ' * (20 - ram // 5)}]\n"
        f"・NETWORK THRU  : {network}\n"
        f"・CORE TEMP     : {random.randint(40, 55)} °C\n"
        f"====================================```"
    )
    await interaction.response.send_message(reply)

# 22. /uuid_generator
@client.tree.command(name="uuid_generator", description="重複確率が限りなくゼロに近い、世界で唯一の識別子(UUID v4)を生成します")
async def uuid_generator_command(interaction: discord.Interaction):
    new_uuid = str(uuid.uuid4()).upper()
    reply = (
        f"🆔 **【GENERATE UNIQUE IDENTIFIER】**\n"
        f"```md\n"
        f"# UUIDv4 ALGORITHM SUCCESS\n"
        f"> KEY: {new_uuid}\n"
        f"----------------------------------------------------```"
    )
    await interaction.response.send_message(reply)

# 23. /epoch_converter
@client.tree.command(name="epoch_converter", description="現在の世界標準「Unixエポックタイム」をリアルタイムでミリ秒抽出します")
async def epoch_converter_command(interaction: discord.Interaction):
    now_epoch = int(time.time())
    reply = (
        f"⏳ **【UNIX TIMESTAMP SALVAGE】**\n"
        f"```ml\n"
        f"・CURRENT EPOCH : {now_epoch}\n"
        f"・HEX FORMAT    : {hex(now_epoch).upper()}\n"
        f"------------------------------------\n"
        f"コンピューターが時を刻む基準の絶対秒数です。```"
    )
    await interaction.response.send_message(reply)

# 24. /cyber_fortune
@client.tree.command(name="cyber_fortune", description="今日のメインシステムとの同期率（あなたのサイバーデバッグ・コード開発運）を占います")
async def cyber_fortune_command(interaction: discord.Interaction):
    fortunes = [
        ("🌟 超大吉 [CRITICAL SUCCESS]", "コードが一発で動く奇跡のバグゼロデー。ビルド速度も通常の3倍です。"),
        ("🟢 吉 [OPTIMAL STABLE]", "スタックオーバーフローを開かずにエラーが解決するでしょう。ラッキーキーは[Tab]。"),
        ("🟡 中吉 [NOMINAL]", "タイポを1つ修正するだけで動く安定した運勢。息抜きに水分補給を。"),
        ("⚡ 凶 [BUG DETECTED]", "セミコロンの打ち忘れ（`;`）に注意。バックアップを多めに取りましょう。"),
        ("🚨 大凶 [KERNEL PANIC]", "予期せぬインデントエラーの予感。コーヒーを飲んで一度落ち着くのが吉。")
    ]
    selected = random.choice(fortunes)
    
    reply = (
        f"🔮 **【CYBERNETIC SYNCHRONIZATION FORTUNE】**\n"
        f"ユーザー: {interaction.user.mention} への診断結果：\n"
        f"```md\n"
        f"# 運勢: {selected[0]}\n"
        f"> 解析結果: {selected[1]}\n"
        f"----------------------------------------------------```"
    )
    await interaction.response.send_message(reply)

# 25. /dice
@client.tree.command(name="dice", description="指定した面数のサイバーダイス（サイコロ）を投げ、完全ランダムな乱数を算出します")
@app_commands.describe(sides="サイコロの面数（例: 6, 20, 100）")
async def dice_command(interaction: discord.Interaction, sides: int = 6):
    if sides < 2:
        await interaction.response.send_message("❌ 2面以上のサイコロを指定してください。", ephemeral=True)
        return
        
    result = random.randint(1, sides)
    reply = f"🎲 **【CYBER DICE ROLL】** `{sides}`面ダイスを振りました ➡️ 出目: **`{result}`**"
    await interaction.response.send_message(reply)

# 26. /text_diff
@client.tree.command(name="text_diff", description="2つの短い文字列の長さと、完全一致しているかを高速コンペア（比較）します")
@app_commands.describe(text1="比較する文字列1", text2="比較する文字列2")
async def text_diff_command(interaction: discord.Interaction, text1: str, text2: str):
    is_match = "🟢 MATCH (完全一致)" if text1 == text2 else "🚨 MISMATCH (不一致)"
    
    reply = (
        f"📊 **【STRING COMPARED ENGINE】**\n"
        f"```ml\n"
        f"・TEXT 1 LEN : {len(text1)} chars\n"
        f"・TEXT 2 LEN : {len(text2)} chars\n"
        f"------------------------------------\n"
        f"・STATUS     : {is_match}\n"
        f"====================================```"
    )
    await interaction.response.send_message(reply)


# --- [STEP 6] Render常時起動維持用 Flaskダミーサーバー内蔵 ---
app = Flask('')

@app.route('/')
def home():
    return "🌐 CYBER BOT SYSTEM: OPERATIONAL AND ALIVE."

def run_flask():
    # Render等の環境に対応するためポート8080でバインド
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = threading.Thread(target=run_flask)
    t.daemon = True
    t.start()


# --- [STEP 7] メイン実行処理 ---
if __name__ == "__main__":
    if not TOKEN:
        print("❌ [CRITICAL ERROR] 環境変数 'DISCORD_TOKEN' が設定されていません。システムを終了します。")
        sys.exit(1)
        
    # 常時起動用 Flask サーバーを別スレッドで開始
    print("📡 [SYSTEM INIT] Flask Webサーバーを起動しています（ポート 8080）...")
    keep_alive()
    
    # Discord Bot 起動
    print("🤖 [SYSTEM INIT] Discordクライアントを接続しています...")
    client.run(TOKEN)
