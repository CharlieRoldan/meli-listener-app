import os, requests, streamlit as st
from urllib.parse import urlencode

st.set_page_config(page_title="MELI LISTENER – OAuth", page_icon="🟡", layout="centered")
st.title("🟡 MELI LISTENER")
st.caption("Market signals, fast.  ·  OAuth Console")

API_AUTH  = "https://auth.mercadolibre.com.ar/authorization"
API_TOKEN = "https://api.mercadolibre.com/oauth/token"

# Intenta deducir la URL pública (funciona en Streamlit Cloud)
try:
    base_url = st.runtime.get_instance().runtime.verified_session_info.browser_server_origin or ""
except Exception:
    base_url = ""

client_id     = st.text_input("Client ID (App ID)", os.getenv("ML_CLIENT_ID",""))
client_secret = st.text_input("Client Secret", os.getenv("ML_CLIENT_SECRET",""), type="password")
redirect_uri  = st.text_input("Redirect URI (exacto)", os.getenv("ML_REDIRECT_URI", (base_url + "/") if base_url else ""))

state = st.text_input("state (opcional)", value="meli-listener")

st.divider()
st.subheader("1) Autorizar en Mercado Libre")

def auth_url():
    return f"{API_AUTH}?" + urlencode({
        "response_type":"code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "state": state
    })

st.link_button("Ir a autorizar", auth_url(), disabled=not (client_id and redirect_uri), use_container_width=True)
st.caption("Tras loguearte, vas a volver a esta misma página con ?code=...")

st.divider()
st.subheader("2) Intercambiar CODE → Tokens")

qp   = st.query_params
code = st.text_input("CODE devuelto por ML", value=qp.get("code",""))

def post_token(payload):
    r = requests.post(API_TOKEN, data=payload, timeout=20)
    if r.status_code >= 400:
        st.error(f"Error {r.status_code}: {r.text[:400]}")
        return None
    return r.json()

if st.button("Intercambiar ahora", type="primary", disabled=not (client_id and client_secret and redirect_uri and code)):
    data = post_token({
        "grant_type": "authorization_code",
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
        "redirect_uri": redirect_uri
    })
    if data:
        st.session_state["access_token"]  = data.get("access_token","")
        st.session_state["refresh_token"] = data.get("refresh_token","")
        st.session_state["expires_in"]    = data.get("expires_in",0)
        st.success("¡Tokens obtenidos!")

access_token  = st.session_state.get("access_token","")
refresh_token = st.session_state.get("refresh_token","")
expires_in    = st.session_state.get("expires_in",0)

if access_token:
    st.code(f"ACCESS_TOKEN (~{expires_in}s):\n{access_token}", language="bash")
if refresh_token:
    st.code(f"REFRESH_TOKEN:\n{refresh_token}", language="bash")

st.divider()
st.subheader("3) Refresh token")
if st.button("Refrescar access_token", disabled=not (client_id and client_secret and refresh_token)):
    data = post_token({
        "grant_type":"refresh_token",
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token
    })
    if data:
        st.session_state["access_token"]  = data.get("access_token","")
        st.session_state["refresh_token"] = data.get("refresh_token", refresh_token)
        st.session_state["expires_in"]    = data.get("expires_in",0)
        st.success("Access token renovado.")

st.divider()
st.subheader("4) Descargar `.env` para tu script")
env_txt  = (f"ML_ACCESS_TOKEN={access_token}\n" if access_token else "")
env_txt += (f"ML_REFRESH_TOKEN={refresh_token}\n" if refresh_token else "")
env_txt += f"ML_CLIENT_ID={client_id}\nML_CLIENT_SECRET={client_secret}\nML_REDIRECT_URI={redirect_uri}\n"

st.download_button("Descargar .env", env_txt.encode("utf-8"),
                   file_name="meli_tokens.env", mime="text/plain",
                   disabled=not access_token)