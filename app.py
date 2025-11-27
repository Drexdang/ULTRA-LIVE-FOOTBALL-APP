# app.py - Ultra Football Live 2025 ⚽
import streamlit as st
from streamlit_extras.row import row
from streamlit_extras.stylable_container import stylable_container
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re
import base64
from datetime import datetime
import pytz

# =========================== PAGE CONFIG ===========================
st.set_page_config(
    page_title="Ultra Football Live • Free HD Streams",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/ultrafooty/live',
        'Report a bug': 'https://github.com/ultrafooty/live/issues',
        'About': 'Free Live Football • All Leagues • 2025'
    }
)

# =========================== CUSTOM CSS (GORGEOUS) ===========================
st.markdown("""
<style>
    .main {background: linear-gradient(135deg, #0f0f1e, #1a1a2e); color: white;}
    .stApp {background: transparent;}
    h1, h2, h3 {font-family: 'Montserrat', sans-serif; color: #00ff88;}
    .match-card {
        background: linear-gradient(145deg, #16213e, #0f3460);
        padding: 18px;
        border-radius: 16px;
        border: 1px solid #00ff8830;
        transition: all 0.3s;
        box-shadow: 0 8px 32px rgba(0,255,136,0.1);
    }
    .match-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 40px rgba(0,255,136,0.3);
        border-color: #00ff88;
    }
    .watch-btn {
        background: linear-gradient(45deg, #ff0055, #ff4500);
        color: white !important;
        padding: 12px 24px;
        border-radius: 50px;
        font-weight: bold;
        text-decoration: none;
        display: inline-block;
    }
    .league-tag {
        background: #00ff8830;
        color: #00ff88;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8em;
        font-weight: bold;
    }
    .live-dot {
        height: 12px; width: 12px; background: #ff0055;
        border-radius: 50%; display: inline-block;
        animation: pulse 1.5s infinite;
    }
    @keyframes pulse {
        0% {box-shadow: 0 0 0 0 rgba(255,0,85,0.7);}
        70% {box-shadow: 0 0 0 10px rgba(255,0,85,0);}
        100% {box-shadow: 0 0 0 0 rgba(255,0,85,0);}
    }
</style>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;700&display=swap" rel="stylesheet">
""", unsafe_allow_html=True)

# =========================== SOURCES (2025 WORKING) ===========================
SOURCES = [
    "https://methstreams.com", "https://footybite.to", "https://weakspell.to",
    "https://markkystreams.com", "https://ripple.isfootball", "https://sportlemons.tv",
    "https://givemeredd.it", "https://soccerstreamshd.com"
]

BIG_TEAMS = ["Real Madrid", "Barcelona", "Manchester", "Liverpool", "Bayern", "PSG", "Juventus", "Milan", "Arsenal", "Chelsea", "Dortmund"]

# =========================== NOTIFICATIONS ===========================
def notify(match_text, link):
    msg = f" LIVE NOW\n{match_text}\nWatch: {link}"
    token = st.secrets.get("TELEGRAM_TOKEN")
    chat = st.secrets.get("TELEGRAM_CHAT_ID")
    discord = st.secrets.get("DISCORD_WEBHOOK")
    if token and chat:
        try:
            requests.get(f"https://api.telegram.org/bot{token}/sendMessage",
                        params={"chat_id": chat, "text": msg}, timeout=5)
        except: pass
    if discord:
        try:
            requests.post(discord, json={"content": msg}, timeout=5)
        except: pass

# =========================== AUTO SOURCE DETECTION ===========================
@st.cache_data(ttl=60)
def get_best_source():
    headers = {"User-Agent": "Mozilla/5.0"}
    for url in SOURCES:
        try:
            start = time.time()
            r = requests.head(url, headers=headers, timeout=7)
            if r.status_code == 200 and time.time() - start < 4:
                return url
        except:
            continue
    return SOURCES[0]  # fallback

# =========================== SCRAPER ===========================
def scrape_live_matches(source):
    matches = []
    try:
        r = requests.get(source, headers={"User-Agent": "Mozilla/5.0"}, timeout=12)
        soup = BeautifulSoup(r.text, "html.parser")

        selectors = ["a[href*='stream']", ".match", ".game", "li", ".event", ".card", "a"]
        for sel in selectors:
            for item in soup.select(sel):
                text = item.get_text(strip=True)
                href = item.get("href", "")
                if not href.startswith("http"):
                    href = requests.compat.urljoin(source, href)

                if any(x in text for x in ["vs", "VS", "Vs", "-", "–", "v"]) and len(text) > 10:
                    if href not in [m["link"] for m in matches]:
                        league = "Unknown"
                        if "Premier" in text or "EPL" in text: league = "Premier League"
                        elif "Champions" in text: league = "UCL"
                        elif "LaLiga" in text: league = "LaLiga"

                        matches.append({
                            "match": text[:120],
                            "link": href,
                            "league": league,
                            "source": source.split("//")[-1].split("/")[0]
                        })

                        # Notify big matches
                        if any(team in text for team in BIG_TEAMS):
                            notify(text, href)
    except: pass
    return matches[:40]

# =========================== MAIN UI ===========================
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("<h1 style='text-align:center; margin-bottom:0;'>ULTRA FOOTBALL LIVE</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#00ff88; font-size:1.2em;'>Free HD Streams • All Leagues • Auto-Refresh Every 45s</p>", unsafe_allow_html=True)

# Live indicator
st.markdown("<p style='text-align:center;'><span class='live-dot'></span> <strong>LIVE</strong> • "
            f"{datetime.now(pytz.timezone('Europe/London')).strftime('%H:%M')} GMT</p>", unsafe_allow_html=True)

source = get_best_source()
matches = scrape_live_matches(source)

if matches:
    st.success(f"Found {len(matches)} Live Matches • Source: {source.split('//')[-1].split('/')[0]}")

    # Filters
    col1, col2 = st.columns(2)
    with col1:
        search = st.text_input("Search team or league", placeholder="e.g. Liverpool, Real Madrid, UCL")
    with col2:
        league_filter = st.multiselect("League", options=["All"] + sorted(set(m["league"] for m in matches)), default="All")

    filtered = matches
    if search:
        filtered = [m for m in filtered if search.lower() in m["match"].lower()]
    if "All" not in league_filter:
        filtered = [m for m in filtered if m["league"] in league_filter]

    # Fancy Match Cards
    for m in filtered:
        with stylable_container(
            key=f"card_{hash(m['link'])}",
            css_styles="""
                div {background: linear-gradient(145deg, #16213e, #0f3460);
                     border-radius: 16px; padding: 20px; margin: 10px 0;
                     border: 1px solid #00ff8830; box-shadow: 0 8px 32px rgba(0,255,136,0.1);}
                div:hover {border-color: #00ff88; transform: translateY(-5px);}
            """
        ):
            cols = st.columns([4, 2, 2])
            with cols[0]:
                st.markdown(f"### {m['match']}")
                st.markdown(f"<span class='league-tag'>{m['league']}</span>", unsafe_allow_html=True)
            with cols[1]:
                st.caption(f"Source: {m['source']}")
                st.caption("Quality: HD • No Lag")
            with cols[2]:
                st.markdown(f"""
                    <a href="{m['link']}" target="_blank">
                        <div class="watch-btn">WATCH LIVE</div>
                    </a>
                """, unsafe_allow_html=True)
else:
    st.error("No live matches right now")
    st.info("Next big matches soon:\n• Manchester Derby\n• El Clásico\n• UCL Knockouts")

# =========================== SIDEBAR ===========================
with st.sidebar:
    st.image("https://i.imgur.com/7vE3K8P.png", width=200)  # Optional logo
    st.header("Big Match Alerts Active")
    st.success("Telegram + Discord\nReal-time notifications")

    st.markdown("### Top Leagues Today")
    st.markdown("- Premier League\n- LaLiga\n- Serie A\n- Bundesliga\n- Champions League")

    st.markdown("### Legal Options")
    st.markdown("[FuboTV Free Trial](https://fubo.tv)\n[ESPN+](https://plus.espn.com)\n[DAZN](https://dazn.com)")

    st.markdown("### Install as App (PWA)")
    st.code("Click ⋮ → Add to Home Screen")

# Auto-refresh + PWA
st.components.v1.html("""
<script>
    setTimeout(() => location.reload(), 45000);
    // PWA manifest
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/sw.js');
    }
</script>
<meta name="theme-color" content="#0f0f1e">
""", height=0)

# Add manifest.json and sw.js in your repo for full PWA