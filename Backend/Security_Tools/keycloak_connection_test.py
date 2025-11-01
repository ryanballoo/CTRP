import requests
from keycloak_config import (
    KEYCLOAK_SERVER_URL,
    KEYCLOAK_REALM,
)

def test_keycloak_connection():
    """
    Tests whether the Keycloak realm is reachable and responding correctly.
    """
    print("🔍 Testing connection to Keycloak...")

    # Construct the OpenID configuration URL
    url = f"{KEYCLOAK_SERVER_URL}realms/{KEYCLOAK_REALM}/.well-known/openid-configuration"

    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            print("✅ Connection successful!")
            data = response.json()
            print(f"🪪 Realm: {data.get('issuer', 'Unknown')}")
            print(f"🔗 Authorization endpoint: {data.get('authorization_endpoint')}")
        else:
            print(f"⚠️ Keycloak responded with status code: {response.status_code}")
            print(response.text)
    except requests.exceptions.RequestException as e:
        print("❌ Failed to connect to Keycloak server.")
        print(f"Error: {e}")

if __name__ == "__main__":
    test_keycloak_connection()
