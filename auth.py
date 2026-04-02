import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()

FIREBASE_API_KEY = os.getenv("FIREBASE_API_KEY")

def login_con_email(email, password):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    try:
        r = requests.post(url, json=payload, timeout=10)
        data = r.json()
        if "idToken" in data:
            return {"success": True, "user": data}
        else:
            error = data.get("error", {}).get("message", "Error desconocido")
            return {"success": False, "error": error}
    except Exception as e:
        return {"success": False, "error": str(e)}

def registro_con_email(email, password, nombre):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_API_KEY}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    try:
        r = requests.post(url, json=payload, timeout=10)
        data = r.json()
        if "idToken" in data:
            url_update = f"https://identitytoolkit.googleapis.com/v1/accounts:update?key={FIREBASE_API_KEY}"
            requests.post(url_update, json={
                "idToken": data["idToken"],
                "displayName": nombre,
                "returnSecureToken": True
            }, timeout=10)
            data["displayName"] = nombre
            return {"success": True, "user": data}
        else:
            error = data.get("error", {}).get("message", "Error desconocido")
            return {"success": False, "error": error}
    except Exception as e:
        return {"success": False, "error": str(e)}

def cerrar_sesion():
    for key in ["usuario", "onboarding_done", "mensajes", "perfil"]:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

def render_login():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Mono:wght@400;500&family=Inter:wght@400;500&display=swap');

    .stApp { background: #080B14; }

    .login-title {
        font-family: 'Syne', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00E5A0, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.2rem;
    }
    .login-subtitle {
        font-family: 'DM Mono', monospace;
        font-size: 0.7rem;
        color: #4B5563;
        text-align: center;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin-bottom: 2rem;
    }
    .error-box {
        background: rgba(248,113,113,0.1);
        border: 1px solid rgba(248,113,113,0.3);
        border-radius: 10px;
        padding: 0.7rem 1rem;
        color: #F87171;
        font-size: 0.85rem;
        margin-top: 0.5rem;
        font-family: 'DM Mono', monospace;
    }
    .success-box {
        background: rgba(0,229,160,0.1);
        border: 1px solid rgba(0,229,160,0.3);
        border-radius: 10px;
        padding: 0.7rem 1rem;
        color: #00E5A0;
        font-size: 0.85rem;
        margin-top: 0.5rem;
        font-family: 'DM Mono', monospace;
    }
    .stTextInput > div > div > input {
        background: #111827 !important;
        border: 1px solid #1E2D45 !important;
        border-radius: 12px !important;
        color: #F0F4FF !important;
        font-family: 'Inter', sans-serif !important;
        padding: 0.7rem 1rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: rgba(0,229,160,0.5) !important;
        box-shadow: 0 0 0 3px rgba(0,229,160,0.08) !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, #00E5A0, #00C48A) !important;
        color: #080B14 !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem !important;
        transition: all 0.2s !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0,229,160,0.25) !important;
    }
    .stRadio > div {
        background: #111827;
        border-radius: 12px;
        padding: 0.5rem;
        border: 1px solid #1E2D45;
    }
    </style>
    """, unsafe_allow_html=True)

    # Inicializar modo
    if "login_modo" not in st.session_state:
        st.session_state.login_modo = "login"

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div style="text-align:center; padding: 2rem 0 1rem 0;">', unsafe_allow_html=True)
        st.markdown('<p class="login-title">💎 VaultIQ</p>', unsafe_allow_html=True)
        st.markdown('<p class="login-subtitle">AI Financial Intelligence</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        modo = st.radio(
            "Modo",
            ["Iniciar sesión", "Crear cuenta"],
            horizontal=True,
            label_visibility="collapsed",
            key="radio_modo"
        )

        st.markdown("<br>", unsafe_allow_html=True)

        if modo == "Iniciar sesión":
            with st.form("form_login"):
                email = st.text_input("Email", placeholder="tu@email.com")
                password = st.text_input("Contraseña", type="password", placeholder="Tu contraseña")
                submit = st.form_submit_button("Entrar a VaultIQ ➤", use_container_width=True)

            if submit:
                if email and password:
                    with st.spinner("Verificando..."):
                        resultado = login_con_email(email, password)
                    if resultado["success"]:
                        user_data = resultado["user"]
                        nombre = user_data.get("displayName") or email.split("@")[0]
                        st.session_state.usuario = {
                            "email": user_data.get("email"),
                            "nombre": nombre,
                            "uid": user_data.get("localId"),
                            "token": user_data.get("idToken"),
                        }
                        st.rerun()
                    else:
                        error_map = {
                            "EMAIL_NOT_FOUND": "❌ No existe una cuenta con ese email",
                            "INVALID_PASSWORD": "❌ Contraseña incorrecta",
                            "INVALID_EMAIL": "❌ Email inválido",
                            "INVALID_LOGIN_CREDENTIALS": "❌ Email o contraseña incorrectos",
                        }
                        error_msg = error_map.get(resultado["error"], f"❌ {resultado['error']}")
                        st.markdown(f'<div class="error-box">{error_msg}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="error-box">⚠️ Por favor llena todos los campos</div>', unsafe_allow_html=True)

        else:
            with st.form("form_registro"):
                nombre = st.text_input("Tu nombre", placeholder="¿Cómo te llamas?")
                email = st.text_input("Email", placeholder="tu@email.com")
                password = st.text_input("Contraseña", type="password", placeholder="Mínimo 6 caracteres")
                submit = st.form_submit_button("Crear mi cuenta ➤", use_container_width=True)

            if submit:
                if email and password and nombre:
                    if len(password) < 6:
                        st.markdown('<div class="error-box">❌ La contraseña debe tener al menos 6 caracteres</div>', unsafe_allow_html=True)
                    else:
                        with st.spinner("Creando tu cuenta..."):
                            resultado = registro_con_email(email, password, nombre)
                        if resultado["success"]:
                            # ✅ Auto-login después de registro
                            user_data = resultado["user"]
                            st.session_state.usuario = {
                                "email": user_data.get("email"),
                                "nombre": nombre,
                                "uid": user_data.get("localId"),
                                "token": user_data.get("idToken"),
                            }
                            st.markdown(f'<div class="success-box">✅ Bienvenido a VaultIQ, {nombre}!</div>', unsafe_allow_html=True)
                            st.rerun()
                        else:
                            error_map = {
                                "EMAIL_EXISTS": "❌ Ya existe una cuenta con ese email",
                                "INVALID_EMAIL": "❌ Email inválido",
                                "WEAK_PASSWORD : Password should be at least 6 characters": "❌ La contraseña debe tener al menos 6 caracteres",
                            }
                            error_msg = error_map.get(resultado["error"], f"❌ {resultado['error']}")
                            st.markdown(f'<div class="error-box">{error_msg}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="error-box">⚠️ Por favor llena todos los campos</div>', unsafe_allow_html=True)

        st.markdown("""
        <p style="text-align:center; font-family:'DM Mono',monospace; font-size:0.65rem; color:#1E2D45; margin-top:1.5rem; letter-spacing:2px;">
            💎 VAULTIQ · TUS DATOS ESTÁN SEGUROS
        </p>
        """, unsafe_allow_html=True)