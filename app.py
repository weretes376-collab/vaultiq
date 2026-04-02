import streamlit as st
import yfinance as yf
import requests
import plotly.graph_objects as go
from openai import OpenAI
from dotenv import load_dotenv
import os
import pandas as pd
from auth import render_login, cerrar_sesion

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(
    page_title="VaultIQ - AI Financiero",
    page_icon="💎",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Inter:wght@300;400;500;600&family=DM+Mono:wght@300;400;500&display=swap');

* { font-family: 'Inter', sans-serif; }
.stApp { background: #080B14; color: #F0F4FF; }

.stApp::before {
    content: '';
    position: fixed;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(ellipse at 20% 20%, rgba(0,229,160,0.04) 0%, transparent 50%),
                radial-gradient(ellipse at 80% 80%, rgba(59,130,246,0.04) 0%, transparent 50%);
    pointer-events: none;
    z-index: 0;
}

.main-title {
    font-family: 'Syne', sans-serif;
    font-size: 3.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #00E5A0 0%, #3B82F6 50%, #F5C842 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0;
    letter-spacing: -2px;
    line-height: 1;
}

.subtitle {
    font-family: 'DM Mono', monospace;
    font-size: 0.75rem;
    color: #4B5563;
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-top: 6px;
}

.live-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: rgba(0,229,160,0.1);
    border: 1px solid rgba(0,229,160,0.3);
    border-radius: 20px;
    padding: 3px 10px;
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    color: #00E5A0;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.live-dot {
    width: 6px; height: 6px;
    background: #00E5A0;
    border-radius: 50%;
    animation: pulse 1.5s infinite;
    display: inline-block;
}

@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.8); }
}

@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

.metric-box {
    background: linear-gradient(135deg, #111827 0%, #0F1729 100%);
    border: 1px solid #1E2D45;
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.6rem;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}

.metric-box::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(0,229,160,0.3), transparent);
}

.metric-box:hover {
    border-color: rgba(0,229,160,0.4);
    transform: translateX(4px);
    box-shadow: -4px 0 20px rgba(0,229,160,0.1);
}

.metric-name {
    font-size: 0.7rem;
    color: #4B5563;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 6px;
    font-family: 'DM Mono', monospace;
}

.metric-price {
    font-family: 'DM Mono', monospace;
    font-size: 1.3rem;
    font-weight: 500;
    color: #F0F4FF;
    margin-bottom: 2px;
}

.metric-change-pos { color: #00E5A0; font-size: 0.8rem; font-family: 'DM Mono', monospace; }
.metric-change-neg { color: #F87171; font-size: 0.8rem; font-family: 'DM Mono', monospace; }

.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #F0F4FF;
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 1.2rem 0 0.8rem 0;
    padding-bottom: 0.6rem;
    border-bottom: 1px solid #1E2D45;
}

.user-msg {
    background: linear-gradient(135deg, #1a2942 0%, #1e3355 100%);
    border-left: 3px solid #3B82F6;
    border-radius: 0 16px 16px 16px;
    padding: 1rem 1.3rem;
    margin: 0.8rem 0;
    color: #F0F4FF;
    animation: fadeInUp 0.3s ease forwards;
    font-size: 0.95rem;
    line-height: 1.6;
}

.ai-msg {
    background: linear-gradient(135deg, #0d1f1a 0%, #0f2518 100%);
    border-left: 3px solid #00E5A0;
    border-radius: 0 16px 16px 16px;
    padding: 1rem 1.3rem;
    margin: 0.8rem 0;
    color: #E8F4F0;
    animation: fadeInUp 0.3s ease forwards;
    font-size: 0.95rem;
    line-height: 1.7;
}

.risk-warning {
    background: linear-gradient(135deg, #1f1a0d 0%, #251e0f 100%);
    border-left: 3px solid #F5C842;
    border-radius: 0 12px 12px 12px;
    padding: 0.7rem 1rem;
    margin: 0.4rem 0 0.8rem 0;
    font-size: 0.82rem;
    color: #D4A843;
    font-family: 'DM Mono', monospace;
}

.msg-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 6px;
    opacity: 0.5;
}

.profile-card {
    background: linear-gradient(135deg, #111827, #0F1729);
    border: 1px solid #1E2D45;
    border-radius: 16px;
    padding: 1.2rem;
    margin-bottom: 1rem;
}

.profile-name {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #F0F4FF;
    margin-bottom: 4px;
}

.level-beginner { background: rgba(59,130,246,0.15); color: #3B82F6; border: 1px solid rgba(59,130,246,0.3); font-family: 'DM Mono', monospace; font-size: 0.7rem; padding: 2px 10px; border-radius: 20px; display: inline-block; }
.level-intermediate { background: rgba(245,200,66,0.15); color: #F5C842; border: 1px solid rgba(245,200,66,0.3); font-family: 'DM Mono', monospace; font-size: 0.7rem; padding: 2px 10px; border-radius: 20px; display: inline-block; }
.level-expert { background: rgba(0,229,160,0.15); color: #00E5A0; border: 1px solid rgba(0,229,160,0.3); font-family: 'DM Mono', monospace; font-size: 0.7rem; padding: 2px 10px; border-radius: 20px; display: inline-block; }

.onboarding-box {
    background: linear-gradient(135deg, #111827, #0F1729);
    border: 1px solid rgba(0,229,160,0.2);
    border-radius: 20px;
    padding: 2.5rem;
    text-align: center;
    animation: fadeInUp 0.5s ease forwards;
}

.typing-indicator {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 1rem 1.3rem;
    background: linear-gradient(135deg, #0d1f1a, #0f2518);
    border-left: 3px solid #00E5A0;
    border-radius: 0 16px 16px 16px;
    margin: 0.8rem 0;
}

.typing-dots { display: flex; gap: 4px; }

.typing-dot {
    width: 6px; height: 6px;
    background: #00E5A0;
    border-radius: 50%;
    animation: typingBounce 1.2s infinite;
}

.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes typingBounce {
    0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
    30% { transform: translateY(-6px); opacity: 1; }
}

.typing-text {
    font-family: 'DM Mono', monospace;
    font-size: 0.75rem;
    color: #00E5A0;
    letter-spacing: 1px;
}

.welcome-screen {
    text-align: center;
    padding: 3rem 2rem;
    animation: fadeInUp 0.6s ease forwards;
}

.feature-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
    margin-top: 1rem;
}

.pill {
    background: rgba(59,130,246,0.08);
    border: 1px solid rgba(59,130,246,0.2);
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.75rem;
    color: #8B95B0;
    font-family: 'DM Mono', monospace;
}

.divider-line {
    height: 1px;
    background: linear-gradient(90deg, transparent, #1E2D45, transparent);
    margin: 1rem 0;
}

.session-card {
    background: #111827;
    border: 1px solid #1E2D45;
    border-radius: 12px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.8rem;
}

.stTextInput > div > div > input {
    background: #111827 !important;
    border: 1px solid #1E2D45 !important;
    border-radius: 14px !important;
    color: #F0F4FF !important;
    font-family: 'Inter', sans-serif !important;
    padding: 0.7rem 1.1rem !important;
}

.stTextInput > div > div > input:focus {
    border-color: rgba(0,229,160,0.5) !important;
    box-shadow: 0 0 0 3px rgba(0,229,160,0.08) !important;
}

.stTextInput > div > div > input::placeholder { color: #374151 !important; }

div[data-testid="stSidebarContent"] {
    background: #080B14 !important;
    border-right: 1px solid #0F1729;
}

.stButton > button {
    background: linear-gradient(135deg, #00E5A0 0%, #00C48A 100%) !important;
    color: #080B14 !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 12px !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(0,229,160,0.25) !important;
}

.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid #1E2D45 !important;
}

.stTabs [data-baseweb="tab"] {
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    color: #4B5563 !important;
    padding: 0.6rem 1.2rem !important;
}

.stTabs [aria-selected="true"] {
    color: #00E5A0 !important;
    border-bottom: 2px solid #00E5A0 !important;
    background: transparent !important;
}

footer { display: none !important; }
#MainMenu { display: none !important; }
header { display: none !important; }
</style>
""", unsafe_allow_html=True)

# ── Constantes ─────────────────────────────────────────────────
NOMBRES_A_TICKERS = {
    "TESLA": "TSLA", "APPLE": "AAPL", "MICROSOFT": "MSFT",
    "GOOGLE": "GOOGL", "AMAZON": "AMZN", "NVIDIA": "NVDA",
    "NETFLIX": "NFLX", "FACEBOOK": "META", "BITCOIN": "BTC",
    "ETHEREUM": "ETH", "SOLANA": "SOL"
}

ACCIONES_COMUNES = ["AAPL", "TSLA", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "SPY", "QQQ", "NFLX"]
CRYPTOS_COMUNES = ["BTC", "ETH", "SOL", "DOGE", "ADA", "XRP"]

CRYPTO_IDS = {
    "BTC": "bitcoin", "ETH": "ethereum", "SOL": "solana",
    "DOGE": "dogecoin", "ADA": "cardano", "XRP": "ripple",
    "BNB": "binancecoin", "AVAX": "avalanche-2"
}

ACTIVOS_RIESGO_ALTO = ["BTC", "ETH", "SOL", "DOGE", "ADA", "XRP", "BNB", "AVAX", "SHIB"]
ADVERTENCIAS_RIESGO = {
    "crypto": "⚠️ Las criptomonedas son activos de alto riesgo y alta volatilidad. Pueden perder más del 50% de su valor en semanas. Solo invierte lo que estés dispuesto a perder completamente.",
    "leverage": "⚠️ El trading con apalancamiento puede resultar en pérdidas mayores a tu inversión inicial. No recomendado para principiantes.",
}

def obtener_precio_accion(ticker):
    try:
        accion = yf.Ticker(ticker)
        hist = accion.history(period="2d")
        if hist.empty:
            return None
        precio_actual = hist["Close"].iloc[-1]
        precio_ayer = hist["Close"].iloc[-2] if len(hist) > 1 else precio_actual
        cambio = ((precio_actual - precio_ayer) / precio_ayer) * 100
        info = accion.info
        return {
            "ticker": ticker,
            "nombre": info.get("longName", ticker),
            "precio": round(precio_actual, 2),
            "cambio_pct": round(cambio, 2),
            "market_cap": info.get("marketCap", "N/A"),
            "pe_ratio": info.get("trailingPE", "N/A"),
            "sector": info.get("sector", "N/A"),
        }
    except:
        return None

def obtener_precio_crypto(simbolo):
    coin_id = CRYPTO_IDS.get(simbolo.upper(), simbolo.lower())
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": coin_id,
            "vs_currencies": "usd",
            "include_24hr_change": "true",
            "include_market_cap": "true"
        }
        r = requests.get(url, params=params, timeout=10)
        data = r.json()
        if coin_id in data:
            return {
                "simbolo": simbolo.upper(),
                "precio": data[coin_id]["usd"],
                "cambio_24h": round(data[coin_id].get("usd_24h_change", 0), 2),
                "market_cap": data[coin_id].get("usd_market_cap", "N/A"),
            }
    except:
        return None

def obtener_historial(ticker, periodo="1y"):
    try:
        activo = yf.Ticker(ticker)
        hist = activo.history(period=periodo)
        return hist if not hist.empty else None
    except:
        return None

def crear_grafico_simple(ticker, periodo="1y"):
    hist = obtener_historial(ticker, periodo)
    if hist is None:
        return None
    ultimo = hist["Close"].iloc[-1]
    primero = hist["Close"].iloc[0]
    color_linea = "#00E5A0" if ultimo >= primero else "#F87171"
    retorno = ((ultimo - primero) / primero) * 100
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hist.index, y=hist["Close"],
        mode="lines", name=ticker,
        line=dict(color=color_linea, width=2),
        fill="tozeroy",
        fillcolor=f"rgba({'0,229,160' if color_linea == '#00E5A0' else '248,113,113'},0.05)"
    ))
    if len(hist) >= 50:
        hist["MA50"] = hist["Close"].rolling(50).mean()
        fig.add_trace(go.Scatter(
            x=hist.index, y=hist["MA50"],
            name="MA50", line=dict(color="#F5C842", width=1, dash="dash"), opacity=0.7
        ))
    if len(hist) >= 200:
        hist["MA200"] = hist["Close"].rolling(200).mean()
        fig.add_trace(go.Scatter(
            x=hist.index, y=hist["MA200"],
            name="MA200", line=dict(color="#3B82F6", width=1, dash="dot"), opacity=0.7
        ))
    fig.update_layout(
        title=f"{ticker}  ·  {retorno:+.2f}%  ·  {periodo.upper()}",
        paper_bgcolor="#111827", plot_bgcolor="#111827",
        font=dict(color="#8B95B0", family="DM Mono", size=11),
        xaxis=dict(gridcolor="#1E2D45", showgrid=True, zeroline=False),
        yaxis=dict(gridcolor="#1E2D45", showgrid=True, zeroline=False),
        height=420, margin=dict(l=50, r=20, t=50, b=40),
        xaxis_rangeslider_visible=False,
        legend=dict(bgcolor="rgba(17,24,39,0.8)", bordercolor="#1E2D45"),
        hovermode="x unified",
    )
    return fig

def crear_grafico_comparacion(ticker1, ticker2, periodo="1y"):
    hist1 = obtener_historial(ticker1, periodo)
    hist2 = obtener_historial(ticker2, periodo)
    if hist1 is None or hist2 is None:
        return None
    norm1 = (hist1["Close"] / hist1["Close"].iloc[0]) * 100
    norm2 = (hist2["Close"] / hist2["Close"].iloc[0]) * 100
    ret1 = round(((hist1["Close"].iloc[-1] / hist1["Close"].iloc[0]) - 1) * 100, 2)
    ret2 = round(((hist2["Close"].iloc[-1] / hist2["Close"].iloc[0]) - 1) * 100, 2)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hist1.index, y=norm1,
        name=f"{ticker1}  {ret1:+.1f}%",
        line=dict(color="#00E5A0", width=2.5)
    ))
    fig.add_trace(go.Scatter(
        x=hist2.index, y=norm2,
        name=f"{ticker2}  {ret2:+.1f}%",
        line=dict(color="#3B82F6", width=2.5)
    ))
    fig.add_hline(y=100, line_dash="dot", line_color="#4B5563", opacity=0.5)
    fig.update_layout(
        title=f"Rendimiento comparado — Base 100 · {periodo.upper()}",
        paper_bgcolor="#111827", plot_bgcolor="#111827",
        font=dict(color="#8B95B0", family="DM Mono", size=11),
        xaxis=dict(gridcolor="#1E2D45"),
        yaxis=dict(gridcolor="#1E2D45", ticksuffix="%"),
        legend=dict(bgcolor="rgba(17,24,39,0.8)", bordercolor="#1E2D45"),
        height=440, margin=dict(l=50, r=20, t=50, b=40),
        hovermode="x unified",
    )
    return fig, ret1, ret2

def simular_inversion(inicial, mensual, retorno_anual, anos):
    registros = []
    balance = inicial
    tasa_mensual = retorno_anual / 12 / 100
    for mes in range(1, anos * 12 + 1):
        balance = (balance + mensual) * (1 + tasa_mensual)
        invertido = inicial + (mensual * mes)
        registros.append({
            "mes": mes, "ano": mes / 12,
            "balance": round(balance, 2),
            "invertido": round(invertido, 2),
            "ganancias": round(balance - invertido, 2)
        })
    return pd.DataFrame(registros)

def detectar_nivel(historial):
    if len(historial) < 2:
        return "beginner"
    textos = " ".join([m["contenido"] for m in historial if m["rol"] == "user"]).upper()
    palabras_experto = ["PE RATIO", "BETA", "VOLATILIDAD", "SHARPE", "DIVERSIFICACION",
                        "REBALANCEO", "APALANCAMIENTO", "OPCIONES", "FUTUROS", "PUTS",
                        "CALLS", "FIBONACCI", "RSI", "MACD", "SOPORTE", "RESISTENCIA"]
    palabras_intermedio = ["ETF", "DIVIDENDO", "PORTAFOLIO", "INDICE", "S&P",
                           "NASDAQ", "RENDIMIENTO", "ESTRATEGIA", "RIESGO", "CRIPTO"]
    score_experto = sum(1 for p in palabras_experto if p in textos)
    score_intermedio = sum(1 for p in palabras_intermedio if p in textos)
    if score_experto >= 2:
        return "expert"
    elif score_intermedio >= 2 or score_experto >= 1:
        return "intermediate"
    else:
        return "beginner"

def detectar_riesgo(pregunta):
    pregunta_upper = pregunta.upper()
    if any(c in pregunta_upper for c in ACTIVOS_RIESGO_ALTO):
        return "crypto"
    if any(p in pregunta_upper for p in ["APALANCAMIENTO", "LEVERAGE", "MARGEN", "MARGIN"]):
        return "leverage"
    return None

def preguntar_streaming(pregunta, contexto="", historial=[], perfil={}, usuario={}):
    nombre = usuario.get("nombre") or perfil.get("nombre", "")
    nivel = perfil.get("nivel", "beginner")
    nivel_instrucciones = {
        "beginner": "El usuario es PRINCIPIANTE. Usa lenguaje muy simple, define términos técnicos, usa analogías cotidianas.",
        "intermediate": "El usuario tiene conocimiento INTERMEDIO. Puedes usar términos financieros comunes.",
        "expert": "El usuario es EXPERTO. Usa terminología técnica avanzada sin explicaciones básicas.",
    }
    saludo = f"El nombre del usuario es {nombre}. " if nombre else ""
    sistema = f"""Eres VaultIQ, un asesor financiero de élite, inteligente y cercano.
    {saludo}
    {nivel_instrucciones.get(nivel, nivel_instrucciones['beginner'])}
    Tienes acceso a datos reales del mercado en tiempo real.
    Cuando tengas datos reales, úsalos con precisión.
    Recuerdas toda la conversación y el perfil del usuario.
    Si el usuario mencionó su edad, capital, o metas, úsalos para personalizar tu respuesta.
    Responde siempre en el mismo idioma que el usuario.
    Usa emojis con moderación.
    MUY IMPORTANTE: Al final de CADA respuesta agrega exactamente esto:
    ---
    💡 **Podrías preguntarme:**
    • [pregunta sugerida relevante 1]
    • [pregunta sugerida relevante 2]
    Máximo 400 palabras en total."""

    messages = [{"role": "system", "content": sistema}]
    for msg in historial[-8:]:
        role = "user" if msg["rol"] == "user" else "assistant"
        messages.append({"role": role, "content": msg["contenido"]})
    mensaje_final = pregunta
    if contexto:
        mensaje_final = f"Datos reales del mercado:\n{contexto}\n\nPregunta: {pregunta}"
    messages.append({"role": "user", "content": mensaje_final})
    stream = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=900,
        temperature=0.4,
        stream=True
    )
    return stream

def detectar_contexto(pregunta):
    pregunta_upper = pregunta.upper()
    for nombre, ticker in NOMBRES_A_TICKERS.items():
        pregunta_upper = pregunta_upper.replace(nombre, ticker)
    contexto = ""
    for ticker in ACCIONES_COMUNES:
        if ticker in pregunta_upper:
            datos = obtener_precio_accion(ticker)
            if datos:
                contexto += f"{ticker}: ${datos['precio']} ({datos['cambio_pct']:+.2f}% hoy)\n"
    for crypto in CRYPTOS_COMUNES:
        if crypto in pregunta_upper:
            datos = obtener_precio_crypto(crypto)
            if datos:
                contexto += f"{datos['simbolo']}: ${datos['precio']:,} ({datos['cambio_24h']:+.2f}% 24h)\n"
    return contexto, pregunta_upper

# ── Login Gate ─────────────────────────────────────────────────
if "usuario" not in st.session_state:
    render_login()
    st.stop()

# ── Session State ──────────────────────────────────────────────
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []
if "perfil" not in st.session_state:
    st.session_state.perfil = {}
if "onboarding_done" not in st.session_state:
    st.session_state.onboarding_done = False

usuario = st.session_state.usuario

# ── Header ─────────────────────────────────────────────────────
col_logo, col_badge = st.columns([3, 1])
with col_logo:
    st.markdown('<h1 class="main-title">💎 VaultIQ</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">AI Financial Intelligence Platform</p>', unsafe_allow_html=True)
with col_badge:
    st.markdown("""
    <div style="text-align:right; padding-top:1.5rem;">
        <span class="live-badge"><span class="live-dot"></span> LIVE DATA</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)
tab1, tab2, tab3, tab4 = st.tabs(["💬  AI Advisor", "📊  Mercado", "🧮  Simulador", "⚖️  Comparar"])

# ════════════════════════════════════════════════════════════════
# TAB 1 — AI CHAT
# ════════════════════════════════════════════════════════════════
with tab1:
    col_chat, col_side = st.columns([2, 1])

    with col_chat:
        if not st.session_state.onboarding_done:
            st.markdown("""
            <div class="onboarding-box">
                <div style="font-size:3rem; margin-bottom:1rem;">💎</div>
                <p style="font-family:'Syne',sans-serif; font-size:1.4rem; font-weight:700; color:#F0F4FF; margin-bottom:0.5rem;">
                    Configura tu perfil
                </p>
                <p style="color:#4B5563; font-size:0.9rem; margin-bottom:1.5rem;">
                    Para darte la mejor experiencia personalizada
                </p>
            </div>
            """, unsafe_allow_html=True)

            with st.form("onboarding_form"):
                st.markdown("**¿Cuál es tu nivel de experiencia?**")
                nivel_input = st.selectbox("Nivel", [
                    "🌱 Principiante — Estoy empezando desde cero",
                    "📈 Intermedio — Ya invierto algo",
                    "🚀 Avanzado — Tengo experiencia sólida"
                ], label_visibility="collapsed")
                comenzar = st.form_submit_button("Comenzar ➤", use_container_width=True)

            if comenzar:
                nivel_map = {
                    "🌱 Principiante — Estoy empezando desde cero": "beginner",
                    "📈 Intermedio — Ya invierto algo": "intermediate",
                    "🚀 Avanzado — Tengo experiencia sólida": "expert",
                }
                st.session_state.perfil = {
                    "nombre": usuario.get("nombre", ""),
                    "nivel": nivel_map[nivel_input],
                }
                st.session_state.onboarding_done = True
                st.rerun()

        else:
            perfil = st.session_state.perfil
            nombre = usuario.get("nombre", perfil.get("nombre", ""))

            st.markdown('<div class="section-title">💬 Pregúntale a VaultIQ</div>', unsafe_allow_html=True)

            preguntas_rapidas = [
                "¿Cuánto vale BTC hoy?",
                "¿Cómo empezar a invertir?",
                "¿Qué es un ETF?",
                "TSLA vs NVDA ¿cuál elegir?",
                "¿Cómo vencer la inflación?",
                "¿Qué es el interés compuesto?",
            ]

            cols_btn = st.columns(3)
            for i, pq in enumerate(preguntas_rapidas):
                with cols_btn[i % 3]:
                    if st.button(pq, key=f"quick_{i}", use_container_width=True):
                        st.session_state.pregunta_rapida = pq

            st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)

            if not st.session_state.mensajes:
                st.markdown(f"""
                <div class="welcome-screen">
                    <span style="font-size:3rem">👋</span>
                    <p style="font-family:'Syne',sans-serif; font-size:1.3rem; font-weight:700; color:#F0F4FF; margin-top:1rem;">
                        Hola, {nombre}
                    </p>
                    <p style="color:#4B5563; font-size:0.9rem;">
                        Estoy listo para ayudarte con cualquier pregunta financiera.<br>
                        Tengo acceso a datos reales del mercado en tiempo real.
                    </p>
                    <div class="feature-pills">
                        <span class="pill">📈 Acciones en tiempo real</span>
                        <span class="pill">₿ Precios crypto</span>
                        <span class="pill">🧮 Simulaciones</span>
                        <span class="pill">⚖️ Comparaciones</span>
                        <span class="pill">🌍 Multi-idioma</span>
                        <span class="pill">🧠 Te recuerdo</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            for i, msg in enumerate(st.session_state.mensajes):
                if msg["rol"] == "user":
                    st.markdown(f"""
                    <div class="user-msg">
                        <div class="msg-label">Tú</div>
                        {msg["contenido"]}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="ai-msg">
                        <div class="msg-label">💎 VaultIQ</div>
                        {msg["contenido"]}
                    </div>
                    """, unsafe_allow_html=True)
                    if "grafico" in msg and msg["grafico"] is not None:
                        st.plotly_chart(msg["grafico"], use_container_width=True)
                    if "riesgo" in msg and msg["riesgo"]:
                        st.markdown(f"""
                        <div class="risk-warning">
                            {ADVERTENCIAS_RIESGO.get(msg["riesgo"], "")}
                        </div>
                        """, unsafe_allow_html=True)
                    if st.button("📋 Copiar", key=f"copy_{i}"):
                        st.toast("✅ Respuesta copiada")

            pregunta_default = st.session_state.pop("pregunta_rapida", "")
            with st.form("chat_form", clear_on_submit=True):
                pregunta_input = st.text_input(
                    "pregunta",
                    value=pregunta_default,
                    placeholder=f"Pregúntame cualquier cosa sobre finanzas, {nombre}...",
                    label_visibility="collapsed"
                )
                enviado = st.form_submit_button("Enviar ➤", use_container_width=True)

            if enviado and pregunta_input:
                st.session_state.mensajes.append({"rol": "user", "contenido": pregunta_input})
                nivel_detectado = detectar_nivel(st.session_state.mensajes)
                st.session_state.perfil["nivel"] = nivel_detectado
                tipo_riesgo = detectar_riesgo(pregunta_input)
                contexto, pregunta_upper = detectar_contexto(pregunta_input)

                typing_placeholder = st.empty()
                typing_placeholder.markdown("""
                <div class="typing-indicator">
                    <div class="typing-dots">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>
                    <span class="typing-text">VaultIQ está analizando...</span>
                </div>
                """, unsafe_allow_html=True)

                stream = preguntar_streaming(
                    pregunta_input, contexto,
                    st.session_state.mensajes,
                    st.session_state.perfil,
                    usuario
                )
                typing_placeholder.empty()

                respuesta_completa = ""
                respuesta_placeholder = st.empty()

                for chunk in stream:
                    if chunk.choices[0].delta.content is not None:
                        respuesta_completa += chunk.choices[0].delta.content
                        respuesta_placeholder.markdown(f"""
                        <div class="ai-msg">
                            <div class="msg-label">💎 VaultIQ</div>
                            {respuesta_completa}▌
                        </div>
                        """, unsafe_allow_html=True)

                respuesta_placeholder.empty()

                grafico = None
                for ticker in ACCIONES_COMUNES:
                    if ticker in pregunta_upper:
                        grafico = crear_grafico_simple(ticker)
                        break

                st.session_state.mensajes.append({
                    "rol": "assistant",
                    "contenido": respuesta_completa,
                    "grafico": grafico,
                    "riesgo": tipo_riesgo
                })
                st.rerun()

    with col_side:
        # Tarjeta de sesión
        st.markdown(f"""
        <div class="session-card">
            <div class="metric-name">SESIÓN ACTIVA</div>
            <div style="font-family:'Syne',sans-serif; font-size:1rem; font-weight:700; color:#F0F4FF; margin-top:4px;">
                👤 {usuario.get("nombre", "Usuario")}
            </div>
            <div style="font-family:'DM Mono',monospace; font-size:0.7rem; color:#4B5563; margin-top:2px;">
                {usuario.get("email", "")}
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.onboarding_done:
            perfil = st.session_state.perfil
            nivel = perfil.get("nivel", "beginner")
            nivel_labels = {
                "beginner": ("🌱 Principiante", "level-beginner"),
                "intermediate": ("📈 Intermedio", "level-intermediate"),
                "expert": ("🚀 Experto", "level-expert"),
            }
            nivel_texto, nivel_clase = nivel_labels.get(nivel, nivel_labels["beginner"])

            st.markdown(f"""
            <div class="profile-card">
                <div class="metric-name">Tu perfil</div>
                <span class="{nivel_clase}">{nivel_texto}</span>
                <div style="font-size:0.75rem; color:#4B5563; font-family:'DM Mono',monospace; margin-top:6px;">
                    Nivel detectado automáticamente
                </div>
            </div>
            """, unsafe_allow_html=True)

        col_b1, col_b2 = st.columns(2)
        with col_b1:
            if st.button("🔄 Perfil", use_container_width=True):
                st.session_state.onboarding_done = False
                st.session_state.mensajes = []
                st.session_state.perfil = {}
                st.rerun()
        with col_b2:
            if st.button("🗑️ Chat", use_container_width=True):
                st.session_state.mensajes = []
                st.rerun()

        if st.button("🚪 Cerrar sesión", use_container_width=True):
            cerrar_sesion()

        st.markdown('<div class="section-title">📊 Mercado Ahora</div>', unsafe_allow_html=True)

        mercado = {
            "S&P 500": ("SPY", "accion"),
            "NASDAQ": ("QQQ", "accion"),
            "Apple": ("AAPL", "accion"),
            "Tesla": ("TSLA", "accion"),
            "Bitcoin": ("BTC", "crypto"),
            "Ethereum": ("ETH", "crypto"),
        }

        for nombre_m, (ticker, tipo) in mercado.items():
            datos = None
            if tipo == "accion":
                datos = obtener_precio_accion(ticker)
                if datos:
                    cambio = datos["cambio_pct"]
                    precio = f"${datos['precio']:,.2f}"
            else:
                datos = obtener_precio_crypto(ticker)
                if datos:
                    cambio = datos["cambio_24h"]
                    precio = f"${datos['precio']:,}"

            if datos:
                color_class = "metric-change-pos" if cambio >= 0 else "metric-change-neg"
                signo = "▲" if cambio >= 0 else "▼"
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-name">{nombre_m}</div>
                    <div class="metric-price">{precio}</div>
                    <div class="{color_class}">{signo} {cambio:+.2f}%</div>
                </div>
                """, unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="section-title">📈 Gráfico de Precio</div>', unsafe_allow_html=True)
    col1, col2 = st.columns([2, 1])
    with col1:
        ticker_buscar = st.text_input("Ticker", placeholder="AAPL, TSLA, BTC-USD, SPY...", key="ticker_search")
    with col2:
        periodo_sel = st.selectbox("Período", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)

    if ticker_buscar:
        with st.spinner(f"Cargando {ticker_buscar.upper()}..."):
            grafico = crear_grafico_simple(ticker_buscar.upper(), periodo_sel)
            if grafico:
                st.plotly_chart(grafico, use_container_width=True)
            else:
                st.error(f"No se encontraron datos para **{ticker_buscar}**.")

    st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🌍 Panel Global</div>', unsafe_allow_html=True)

    todos = {
        "📈 Índices": [("S&P 500", "SPY"), ("NASDAQ", "QQQ"), ("Dow Jones", "DIA")],
        "🏢 Top Acciones": [("Apple", "AAPL"), ("Tesla", "TSLA"), ("NVIDIA", "NVDA"), ("Microsoft", "MSFT")],
        "₿ Crypto": [("Bitcoin", "BTC"), ("Ethereum", "ETH"), ("Solana", "SOL")],
    }

    for categoria, activos in todos.items():
        st.markdown(f"**{categoria}**")
        cols = st.columns(len(activos))
        for i, (nombre_a, ticker) in enumerate(activos):
            with cols[i]:
                if ticker in ["BTC", "ETH", "SOL"]:
                    datos = obtener_precio_crypto(ticker)
                    if datos:
                        cambio = datos["cambio_24h"]
                        color = "normal" if cambio >= 0 else "inverse"
                        st.metric(nombre_a, f"${datos['precio']:,}", f"{cambio:+.2f}%", delta_color=color)
                else:
                    datos = obtener_precio_accion(ticker)
                    if datos:
                        cambio = datos["cambio_pct"]
                        color = "normal" if cambio >= 0 else "inverse"
                        st.metric(nombre_a, f"${datos['precio']:,.2f}", f"{cambio:+.2f}%", delta_color=color)
        st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)

with tab3:
    st.markdown('<div class="section-title">🧮 Simulador de Inversión</div>', unsafe_allow_html=True)
    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("**Configura tu simulación:**")
        inicial = st.number_input("Inversión inicial ($)", min_value=0, max_value=1000000, value=5000, step=500)
        mensual = st.number_input("Aporte mensual ($)", min_value=0, max_value=50000, value=500, step=50)
        preset = st.selectbox("Escenario de retorno", [
            "Personalizado",
            "S&P 500 histórico (~10%)",
            "Conservador (~4%)",
            "Agresivo (~15%)",
            "Cuenta de ahorro (~4.5%)",
        ])
        presets_map = {
            "S&P 500 histórico (~10%)": 10.0,
            "Conservador (~4%)": 4.0,
            "Agresivo (~15%)": 15.0,
            "Cuenta de ahorro (~4.5%)": 4.5,
        }
        if preset != "Personalizado":
            retorno = presets_map[preset]
            st.info(f"Retorno anual: **{retorno}%**")
        else:
            retorno = st.slider("Retorno anual (%)", 1.0, 30.0, 10.0, 0.5)
        anos = st.slider("Años de inversión", 1, 40, 20)

    with col2:
        df = simular_inversion(inicial, mensual, retorno, anos)
        final = df["balance"].iloc[-1]
        invertido = df["invertido"].iloc[-1]
        ganancias = df["ganancias"].iloc[-1]
        multiplo = final / invertido if invertido > 0 else 1

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Balance Final", f"${final:,.0f}")
        k2.metric("Total Invertido", f"${invertido:,.0f}")
        k3.metric("Ganancias", f"${ganancias:,.0f}", f"+{(ganancias/invertido*100):.0f}%")
        k4.metric("Múltiplo", f"{multiplo:.1f}x")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["ano"], y=df["balance"], name="Valor del portafolio",
            line=dict(color="#00E5A0", width=3),
            fill="tozeroy", fillcolor="rgba(0,229,160,0.06)"
        ))
        fig.add_trace(go.Scatter(
            x=df["ano"], y=df["invertido"], name="Lo que invertiste",
            line=dict(color="#3B82F6", width=2, dash="dash")
        ))
        fig.add_trace(go.Scatter(
            x=df["ano"], y=df["ganancias"], name="Ganancias del mercado",
            line=dict(color="#F5C842", width=2)
        ))
        fig.update_layout(
            title=f"${inicial:,} inicial + ${mensual}/mes · {retorno}% anual · {anos} años",
            paper_bgcolor="#111827", plot_bgcolor="#111827",
            font=dict(color="#8B95B0", family="DM Mono", size=11),
            xaxis=dict(gridcolor="#1E2D45", title="Años"),
            yaxis=dict(gridcolor="#1E2D45", tickprefix="$", tickformat=","),
            legend=dict(bgcolor="rgba(17,24,39,0.8)", bordercolor="#1E2D45"),
            height=420, margin=dict(l=50, r=20, t=50, b=40),
            hovermode="x unified",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("**📅 Hitos clave:**")
        hitos = df[df["ano"].apply(lambda x: abs(x - round(x)) < 0.1 and round(x) % 5 == 0)]
        hitos_display = hitos[["ano", "balance", "invertido", "ganancias"]].copy()
        hitos_display.columns = ["Año", "Balance", "Invertido", "Ganancias"]
        hitos_display["Año"] = hitos_display["Año"].apply(lambda x: f"Año {int(x)}")
        hitos_display["Balance"] = hitos_display["Balance"].apply(lambda x: f"${x:,.0f}")
        hitos_display["Invertido"] = hitos_display["Invertido"].apply(lambda x: f"${x:,.0f}")
        hitos_display["Ganancias"] = hitos_display["Ganancias"].apply(lambda x: f"${x:,.0f}")
        st.dataframe(hitos_display, hide_index=True, use_container_width=True)

with tab4:
    st.markdown('<div class="section-title">⚖️ Comparar Activos</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        activo1 = st.text_input("Activo 1", value="SPY", placeholder="SPY, AAPL, BTC-USD...")
    with col2:
        activo2 = st.text_input("Activo 2", value="BTC-USD", placeholder="QQQ, TSLA, ETH-USD...")
    with col3:
        periodo_comp = st.selectbox("Período", ["3mo", "6mo", "1y", "2y", "5y"], index=2, key="periodo_comp")

    if st.button("⚡ Comparar Ahora", use_container_width=True):
        with st.spinner("Analizando rendimiento histórico..."):
            resultado = crear_grafico_comparacion(activo1.upper(), activo2.upper(), periodo_comp)

        if resultado:
            fig, ret1, ret2 = resultado
            st.plotly_chart(fig, use_container_width=True)

            col_a, col_b = st.columns(2)
            with col_a:
                color = "#00E5A0" if ret1 >= 0 else "#F87171"
                st.markdown(f"""
                <div class="metric-box" style="text-align:center; padding:1.5rem;">
                    <div class="metric-name">{activo1.upper()}</div>
                    <div style="font-family:'DM Mono'; font-size:2rem; font-weight:500; color:{color};">{ret1:+.2f}%</div>
                    <div style="font-size:0.75rem; color:#4B5563; margin-top:4px;">en {periodo_comp}</div>
                </div>
                """, unsafe_allow_html=True)
            with col_b:
                color = "#00E5A0" if ret2 >= 0 else "#F87171"
                st.markdown(f"""
                <div class="metric-box" style="text-align:center; padding:1.5rem;">
                    <div class="metric-name">{activo2.upper()}</div>
                    <div style="font-family:'DM Mono'; font-size:2rem; font-weight:500; color:{color};">{ret2:+.2f}%</div>
                    <div style="font-size:0.75rem; color:#4B5563; margin-top:4px;">en {periodo_comp}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)
            if st.button("💎 Analizar con VaultIQ AI", use_container_width=True):
                contexto_comp = f"{activo1.upper()}: {ret1:+.2f}% en {periodo_comp}\n{activo2.upper()}: {ret2:+.2f}% en {periodo_comp}"
                stream = preguntar_streaming(
                    f"Analiza la diferencia de rendimiento entre {activo1.upper()} y {activo2.upper()} en los últimos {periodo_comp}. ¿Qué tipo de inversor debería elegir cada uno?",
                    contexto_comp, [], st.session_state.get("perfil", {}), usuario
                )
                respuesta_comp = ""
                comp_placeholder = st.empty()
                for chunk in stream:
                    if chunk.choices[0].delta.content is not None:
                        respuesta_comp += chunk.choices[0].delta.content
                        comp_placeholder.markdown(f"""
                        <div class="ai-msg">
                            <div class="msg-label">💎 VaultIQ</div>
                            {respuesta_comp}▌
                        </div>
                        """, unsafe_allow_html=True)
                comp_placeholder.markdown(f"""
                <div class="ai-msg">
                    <div class="msg-label">💎 VaultIQ</div>
                    {respuesta_comp}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.error("No se pudieron obtener datos. Verifica que los tickers sean correctos.")

st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)
st.markdown("""
<p style="text-align:center; font-family:'DM Mono',monospace; font-size:0.65rem; color:#1E2D45; letter-spacing:2px; padding:0.5rem 0;">
💎 VAULTIQ · AI FINANCIAL INTELLIGENCE · SOLO PARA FINES EDUCATIVOS
</p>
""", unsafe_allow_html=True)