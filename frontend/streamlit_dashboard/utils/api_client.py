import os

import requests
import streamlit as st

DJANGO_API_URL = os.getenv("DJANGO_API_URL", "http://django_api:8000")


def _headers():
    token = st.session_state.get("access_token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def login(username, password):
    resp = requests.post(
        f"{DJANGO_API_URL}/api/auth/login/",
        json={"username": username, "password": password},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def register(username, email, password, first_name="", last_name=""):
    resp = requests.post(
        f"{DJANGO_API_URL}/api/auth/register/",
        json={
            "username": username, "email": email, "password": password,
            "first_name": first_name, "last_name": last_name,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def get(path, params=None):
    resp = requests.get(f"{DJANGO_API_URL}{path}", headers=_headers(), params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def post(path, json=None, files=None, data=None):
    resp = requests.post(
        f"{DJANGO_API_URL}{path}", headers=_headers(), json=json, files=files, data=data, timeout=120
    )
    resp.raise_for_status()
    return resp.json()


def is_authenticated():
    return "access_token" in st.session_state
