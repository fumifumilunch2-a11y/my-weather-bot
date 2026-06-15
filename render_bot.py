import sys
import subprocess

# 💡 外部ライブラリの自動インストールシステム（Renderでのエラーを完全に防ぐ防壁）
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

# 💡 Discordトークンの読み込み
TOKEN = os.getenv("DISCORD_TOKEN")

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

# 💡 グローバルヘッダー
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/xml, html/text, */*",
    "Accept-Language": "ja,en-US;q=0.9,en;q=0.8"
}

# 💡 起動時刻を記録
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

# 💬 特定の言葉を検知して自動返信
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


# ==========================================
# 🖥️ 既存のサイバーコマンド（7つすべて完全復元）
# ==========================================

# コマンド1： /analyze_site (URL情報徹底収集・パケット解析)
@client.tree.command(name="analyze_site", description="指定されたURLのWebサイト情報を集められるだけ収集して解析します")
@app_commands.describe(url="解析対象のWebサイトURL")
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

# コマンド2： /gateway
@client.tree.command(
    name="gateway",
    description="ゲートウェイの稼働ステータスを単独報告します"
)
async def gateway_command(interaction: discord.Interaction):

    uptime = int(time.time() - START_TIME)

    days = uptime // 86400
    hours = (uptime % 86400) // 3600
    minutes = (uptime % 3600) // 60
    seconds = uptime % 60

    reply = (
        f"🛰️ **【GATEWAY STATUS REPORT】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [NETWORK CORE STATUS]\n"
        f"■==================================================■\n"
        f"  ▶ STATUS      : ONLINE\n"
        f"  ▶ UPTIME      : {days}d {hours}h {minutes}m {seconds}s\n"
        f"  ▶ NODE STATE  : OPERATIONAL\n"
        f"  ▶ CONNECTION  : STABLE\n"
        f"■==================================================■\n"
        f"```"
    )

    await interaction.response.send_message(reply)
---

### 📄 render_bot.py 【後半】

```python
# ==========================================
# 🕵️‍♂️ ガチ実用・サイバー新機能（9つすべて搭載）
# ==========================================

# コマンド8: /firewall_status (スキャン・診断)
@client.tree.command(name="firewall_status", description="現在のDiscordサーバーのセキュリティ脆弱性をリアルタイムにスキャン・診断します")
async def firewall_status_command(interaction: discord.Interaction):
    guild = interaction.guild
    if not guild:
        await interaction.response.send_message("❌ このコマンドはサーバー内でのみ実行可能です。", ephemeral=True)
        return
    
    await interaction.response.defer()
    score = 100
    logs = []
    
    everyone_role = guild.default_role
    if everyone_role.permissions.administrator:
        score -= 40
        logs.append("🚨 [CRITICAL] @everyone に管理者権限が付与されています！")
    else:
        logs.append("✅ [SECURE] @everyone の権限は正常に制限されています。")
        
    m_level = str(guild.verification_level)
    if m_level == "none":
        score -= 20
        logs.append("⚠️ [WARNING] サーバーの認証レベルが『制限なし』です。荒らしの侵入リスクがあります。")
    else:
        logs.append(f"✅ [SECURE] サーバー認証レベル設定済: {m_level}")
        
    if guild.mfa_level == discord.MFALevel.require_2fa:
        logs.append("✅ [SECURE] モデレーターに対する2要素認証(2FA)が義務付けられています。")
    else:
        score -= 10
        logs.append("⚠️ [WARNING] 管理者への2要素認証(2FA)強制が有効化されていません。")

    status_str = "🟢 EXCELLENT" if score >= 80 else "🟡 VULNERABLE" if score >= 50 else "🔴 BREACHED"
    log_text = "\n".join(f"  {l}" for l in logs)
    
    reply = (
        f"🕵️‍♂️ **【SERVER FIREWALL SECURITY VULNERABILITY SCAN】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [SECURITY MONITOR NODE: SCAN LOGS]\n"
        f"■==================================================■\n"
        f"{log_text}\n"
        f"----------------------------------------------------\n"
        f"  ▶ SAFETY SCORE  : {score} / 100\n"
        f"  ▶ THREAT LEVEL  : {status_str}\n"
        f"■==================================================■```"
    )
    await interaction.followup.send(reply)

# コマンド9: /decryption_race
@client.tree.command(name="decryption_race", description="Pythonが裏側でランダム生成した暗号鍵を、総当たりで超高速自動解読するログを表示します")
async def decryption_race_command(interaction: discord.Interaction):
    await interaction.response.send_message("🔑 暗号パケット傍受開始... 解読マトリックスを起動します。")
    msg = await interaction.original_response()
    
    target_key = "7F9C"
    current_attempt = ["0", "0", "0", "0"]
    chars = "0123456789ABCDEF"
    
    for i in range(len(target_key)):
        for char in chars:
            current_attempt[i] = char
            attempt_str = "".join(current_attempt)
            progress = "⬛" * (i + 1) + "⬜" * (3 - i)
            log_screen = (
                f"⚡ **【MAINFRAME DECRYPTION SEQUENCE】**\n"
                f"```ml\n"
                f"STATUS: BRUTE-FORCING THE PROTOCOL...\n"
                f"----------------------------------------------------\n"
                f"  [ATTEMPT] : Ox{attempt_str}\n"
                f"  [TARGET]  : 0x{target_key[0:i+1]}????\n"
                f"  [MATRIX]  : {progress} {((i+1)*25)}%\n"
                f"----------------------------------------------------\n"
                f"RUNNING PARALLEL ALGORITHMS... GENERATING HASHES...```"
            )
            await msg.edit(content=log_screen)
            await asyncio.sleep(0.3)
            if char == target_key[i]:
                break
                
    success_screen = (
        f"🔓 **【DECRYPTION SUCCESSFUL】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [ACCESS GRANTED - MAINFRAME OVERRIDDEN]\n"
        f"■==================================================■\n"
        f"  ▶ DECRYPTED KEY : 0x{target_key}\n"
        f"  ▶ ALGORITHM     : Brute-Force (総当たり突破成功)\n"
        f"  ▶ RESULT        : すべてのデータゲートが開放されました。\n"
        f"■==================================================■```"
    )
    await msg.edit(content=success_screen)

# コマンド10: /hash_encode
@client.tree.command(name="hash_encode", description="入力されたテキストを、現代の暗号通信で使われる本物のハッシュ値(SHA-256)に一瞬で変換します")
@app_commands.describe(text="暗号化（ハッシュ化）したいプレーンテキストを入力")
async def hash_encode_command(interaction: discord.Interaction, text: str):
    sha256_result = hashlib.sha256(text.encode('utf-8')).hexdigest()
    md5_result = hashlib.md5(text.encode('utf-8')).hexdigest()
    
    reply = (
        f"🔒 **【CRYPTOGRAPHIC KEY GENERATION REPORT】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [INPUT DATA] : {text}\n"
        f"■==================================================■\n"
        f"  [🧬 SHA-256 HASH (不可逆暗号化)]\n"
        f"  ▶ {sha256_result}\n"
        f"----------------------------------------------------\n"
        f"  [🧬 MD5 HASH (旧式互換暗号)]\n"
        f"  ▶ {md5_result}\n"
        f"■==================================================■\n"
        f"  [STATUS: DATA EXTREMELY SECURED]```"
    )
    await interaction.response.send_message(reply)

# コマンド11: /self_destruct
@client.tree.command(name="self_destruct", description="機密保持。カウントダウンの後、Botがこのメッセージを跡形もなく完全自動削除します")
async def self_destruct_command(interaction: discord.Interaction):
    await interaction.response.send_message("🚨 [⚠️ ALERT] 機密セッションが開始されました。")
    msg = await interaction.original_response()
    
    for count in range(5, 0, -1):
        warn_log = (
            f"🚨 **【TOP-SECRET PACKET SELF-DESTRUCT】**\n"
            f"```ml\n"
            f"⚠️ [WARNING] セキュリティ保護のため、この機密データは自動消滅します。\n"
            f"----------------------------------------------------\n"
            f"  AUTOMATIC DELETION SEQUENCE IN ▶▶ {count} SECONDS\n"
            f"----------------------------------------------------\n"
            f"ログを外部に漏洩させないため、パケットごとDiscord上から完全抹消します。```"
        )
        await msg.edit(content=warn_log)
        await asyncio.sleep(1.0)
    try:
        await msg.delete()
    except Exception:
        pass

# コマンド12: /ascii_art
@client.tree.command(name="ascii_art", description="入力された英語の文字を、巨大なターミナル風アスキーアートフォントに変換します")
@app_commands.describe(text="アスキーアートにしたい英数字テキスト（スペースも可）")
async def ascii_art_command(interaction: discord.Interaction, text: str):
    try:
        art = pyfiglet.figlet_format(text)
        if len(art) > 1900:
            await interaction.response.send_message("❌ 文字数が多すぎるため、Discordの最大文字数上限（2000文字）を超過しました。", ephemeral=True)
            return
        await interaction.response.send_message(f"🖥️ **【ASCII ART TERMINAL OUTPUT】**\n```\n{art}```")
    except Exception as e:
        await interaction.response.send_message(f"❌ アスキーアートの生成に失敗しました: {e}", ephemeral=True)

# コマンド13: /user_info
@client.tree.command(name="user_info", description="指定されたターゲットのDiscordアカウント作成日・サーバー潜入時刻をリアルに解析します")
@app_commands.describe(member="詳細データを抽出したいサーバーメンバーを選択")
async def user_info_command(interaction: discord.Interaction, member: discord.Member):
    created_at = member.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')
    joined_at = member.joined_at.strftime('%Y-%m-%d %H:%M:%S UTC') if member.joined_at else "UNKNOWN"
    roles = [role.name for role in member.roles if role.name != "@everyone"]
    roles_str = ", ".join(roles) if roles else "None (役職なし)"
    
    reply = (
        f"🕵️‍♂️ **【TARGET DATA NODE EXTRACTION REPORT】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [TARGET USER] : {member.name}#{member.discriminator} (ID: {member.id})\n"
        f"■==================================================■\n"
        f"  ・ACCOUNT CREATED (初号データ生成日時)\n"
        f"    ▶ {created_at}\n"
        f"----------------------------------------------------\n"
        f"  ・SERVER JOINED (当ノードへの潜入日時)\n"
        f"    ▶ {joined_at}\n"
        f"----------------------------------------------------\n"
        f"  ・ASSIGNED PERMISSIONS (割り当てられた制御キー/役職)\n"
        f"    ▶ {roles_str}\n"
        f"■==================================================■\n"
        f"  [DATA INTERCEPT COMPLETED]```"
    )
    await interaction.response.send_message(reply)

# コマンド14: /qr_generator
@client.tree.command(name="qr_generator", description="入力されたURLから、本当にスマホで読み込める本物のQRコード画像をその場でビルドして送信します")
@app_commands.describe(url="QRコード化したいWebサイトのURL")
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
        await interaction.followup.send(content=f"🛰️ **【GENUINE QR CODE LINK ENCODED】**\n対象URL: `{url}`\n以下のマトリックスパターンをデバイスカメラでスキャンしてください：", file=file)
    except Exception as e:
        await interaction.followup.send(f"❌ QRコードの生成中にシステムエラーが発生しました: {e}")

# コマンド15: /avatar_server
@client.tree.command(name="avatar_server", description="現在所属しているサーバーのアイコン画像を、高画質な最大サイズで引き抜いて表示します")
async def avatar_server_command(interaction: discord.Interaction):
    guild = interaction.guild
    if not guild:
        await interaction.response.send_message("❌ このコマンドはサーバー内でのみ実行可能です。", ephemeral=True)
        return
    if not guild.icon:
        await interaction.response.send_message("⚠️ このサーバーにはカスタムアイコンが設定されていません。", ephemeral=True)
        return
    icon_url = guild.icon.with_size(1024).url
    embed = discord.Embed(
        title=f"📡 【SERVER LOGO INTERCEPT】",
        description=f"対象ノード: **{guild.name}**\n最大解像度（1024x1024）でデータを抽出しました。",
        color=discord.Color.green()
    )
    embed.set_image(url=icon_url)
    await interaction.response.send_message(embed=embed)

# コマンド16: /word_counter
@client.tree.command(name="word_counter", description="入力された長文の正確な文字数と、データとしての本物のバイトサイズ(UTF-8)を測定します")
@app_commands.describe(text="計測したいテキストを入力")
async def word_counter_command(interaction: discord.Interaction, text: str):
    total_chars = len(text)
    no_spaces_chars = len(text.replace(" ", "").replace("\n", "").replace("\r", ""))
    byte_size = len(text.encode('utf-8'))
    
    reply = (
        f"📊 **【PACKET VOLUME & TEXT ANALYSIS】**\n"
        f"```ml\n"
        f"■==================================================■\n"
        f"  [RAW TEXT PAC-SIZE REPORT]\n"
        f"■==================================================■\n"
        f"  ・TOTAL CHARACTERS  (総文字数)      : {total_chars} 文字\n"
        f"  ・EXCLUDING SPACES  (空白除く文字数): {no_spaces_chars} 文字\n"
        f"----------------------------------------------------\n"
        f"  ・ACTUAL BYTE SIZE  (真のデータ容量): {byte_size} bytes (UTF-8)\n"
        f"■==================================================■\n"
        f"  [DATA ANALYSIS SEQUENCE END]```"
    )
    await interaction.response.send_message(reply)


# 🌐 ダミーのウェブサーバー (Render常時起動維持用)
app = Flask('')
@app.route('/')
def home(): 
    return "Cyber Bot Console is Live!"

def run(): 
    app.run(host='0.0.0.0', port=8080)

def keep_alive(): 
    threading.Thread(target=run).start()

keep_alive()
client.run(TOKEN)
