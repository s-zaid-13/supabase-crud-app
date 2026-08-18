import os
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


def get_config(key: str, default: str = None):
    value = os.getenv(key)
    if value:
        return value
    try:
        return st.secrets[key]
    except Exception:
        return default


SUPABASE_URL = get_config("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = get_config("SUPABASE_SERVICE_ROLE_KEY")
SUPABASE_BUCKET = get_config("SUPABASE_BUCKET", "user-files")

if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
    raise EnvironmentError("Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY. ")


st.write("URL:", repr(SUPABASE_URL))
st.write(
    "KEY length:",
    len(SUPABASE_SERVICE_ROLE_KEY) if SUPABASE_SERVICE_ROLE_KEY else "EMPTY",
)
st.write(
    "KEY starts:",
    repr(SUPABASE_SERVICE_ROLE_KEY[:15]) if SUPABASE_SERVICE_ROLE_KEY else "N/A",
)

_client: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)


def get_client() -> Client:
    return _client
