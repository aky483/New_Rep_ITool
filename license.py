import requests
import json
import os
from datetime import datetime

BACKEND_URL = "https://cvolvepro.com/orbyneai/api/verify-license"

LICENSE_DIR = os.path.join(os.getenv("APPDATA"), "OrbyneAI")
LICENSE_FILE = os.path.join(LICENSE_DIR, "license.json")


def save_license(license_key: str, expires_on: str):
    os.makedirs(LICENSE_DIR, exist_ok=True)
    with open(LICENSE_FILE, "w") as f:
        json.dump({
            "license_key": license_key,
            "expires_on": expires_on
        }, f)


def load_license():
    if not os.path.exists(LICENSE_FILE):
        return None
    with open(LICENSE_FILE) as f:
        return json.load(f)


def verify_with_backend(license_key: str):
    r = requests.post(
        BACKEND_URL,
        json={"license_key": license_key},
        timeout=10
    )
    return r.json()


def is_license_valid():
    data = load_license()
    if not data:
        return False

    try:
        expires = datetime.fromisoformat(
            data["expires_on"].replace("Z", "+00:00")
        )

        now = datetime.now(expires.tzinfo)
        return now < expires
    except Exception as e:
        print("License validation error:", e)
        return False
