import requests

# Backend servisinin bilgisayarımızdaki adresi
BASE_URL = "http://127.0.0.1:8000"


def get_airplanes(token: str = None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.get(
        BASE_URL + "/airplanes/live",
        headers=headers,
        timeout=15
    )
    response.raise_for_status()
    data = response.json()
    return data["airplanes"]


def register_user(user_name: str, email: str, password: str, role_id: int = 1):
    payload = {
        "user_name": user_name,
        "email": email,
        "password": password,
        "role_id": role_id
    }
    response = requests.post(
        BASE_URL + "/auth/register",
        json=payload,
        timeout=15
    )
    return response


def login_user(username_or_email: str, password: str):
    # Backend OAuth2PasswordRequestForm beklediği için data= (form-data) kullanıyoruz
    form_data = {
        "username": username_or_email,
        "password": password
    }
    response = requests.post(
        BASE_URL + "/auth/login",
        data=form_data,
        timeout=15
    )
    return response


def get_current_user(token: str):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        BASE_URL + "/auth/me",
        headers=headers,
        timeout=15
    )
    return response

def get_alerts(token: str, status: str | None = None):
    url = f"{BASE_URL}/alerts/"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    params = {}
    if status and status in ("ACTIVE", "PASSIVE"):
        params["status"] = status

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            return True, response.json()
        else:
            detail = response.json().get("detail", "Alarmlar alınamadı.")
            return False, detail
    except Exception as e:
        return False, f"Bağlantı hatası: {e}"
