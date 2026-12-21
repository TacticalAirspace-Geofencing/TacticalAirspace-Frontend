import requests

# Backend servisinin Railway üzerindeki canlı adresi
BASE_URL = "https://tacticalairspace-backend-production.up.railway.app"
REQUEST_TIMEOUT = (5, 25)  # (connect_timeout, read_timeout)


def get_airplanes(token: str = None, mock: bool = False):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    params = {"mock": "true" if mock else "false"}

    response = requests.get(
        f"{BASE_URL}/airplanes/live",
        headers=headers,
        params=params,
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    data = response.json()
    return data.get("airplanes", [])


def register_user(user_name: str, email: str, password: str, role_id: int = 1):
    payload = {
        "user_name": user_name,
        "email": email,
        "password": password,
        "role_id": role_id,
    }
    return requests.post(
        f"{BASE_URL}/auth/register",
        json=payload,
        timeout=REQUEST_TIMEOUT,
    )


def login_user(username_or_email: str, password: str):
    # Backend OAuth2PasswordRequestForm beklediği için data= (form-data) kullanıyoruz
    form_data = {
        "username": username_or_email,
        "password": password,
    }
    return requests.post(
        f"{BASE_URL}/auth/login",
        data=form_data,
        timeout=REQUEST_TIMEOUT,
    )


def get_current_user(token: str):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(
        f"{BASE_URL}/auth/me",
        headers=headers,
        timeout=REQUEST_TIMEOUT,
    )

def get_geofences(token: str):
    if not token:
        return []
    try:
        response = requests.get(
            f"{BASE_URL}/geofences/",
            headers={"Authorization": f"Bearer {token}"},
            timeout=REQUEST_TIMEOUT,
        )
        if response.status_code == 200:
            data = response.json()
            return data if isinstance(data, list) else []
        print(f"[API] /geofences/ hata: {response.status_code} | {response.text[:150]}")
        return []
    except Exception as e:
        print(f"[API] /geofences/ istek hatası: {e}")
        return []


def get_alerts(token: str, status: str | None = None):
    if not token:
        return []
    params = {}
    if status in ("ACTIVE", "PASSIVE"):
        params["status"] = status
    try:
        response = requests.get(
            f"{BASE_URL}/alerts/",
            headers={"Authorization": f"Bearer {token}"},
            params=params,
            timeout=REQUEST_TIMEOUT,
        )
        if response.status_code == 200:
            data = response.json()
            return data if isinstance(data, list) else []
        print(f"[API] /alerts/ hata: {response.status_code} | {response.text[:150]}")
        return []
    except Exception as e:
        print(f"[API] /alerts/ istek hatası: {e}")
        return []
