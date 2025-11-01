import requests
from requests.auth import HTTPBasicAuth

# Wazuh Manager API endpoint (default port 55000)
WAZUH_API_URL = "https://localhost:55000"
WAZUH_USER = "wazuh-wui"     # Default API user in Wazuh containers
WAZUH_PASSWORD = "wazuh-wui" # Default password (change if you modified it)

def test_wazuh_connection():
    """
    Tests if the Wazuh API is reachable and responding.
    """
    print("🔍 Testing connection to Wazuh Manager...")

    try:
        # Disable SSL verification because Wazuh uses self-signed certs
        response = requests.get(
            f"{WAZUH_API_URL}/security/user/authenticate",
            auth=HTTPBasicAuth(WAZUH_USER, WAZUH_PASSWORD),
            verify=False,  # Ignore SSL cert warnings
            timeout=10
        )

        if response.status_code == 200:
            print("✅ Connection successful!")
            data = response.json()
            print(f"🔑 Token: {data.get('data', {}).get('token', 'N/A')[:40]}...")
        elif response.status_code == 401:
            print("⚠️ Unauthorized — check your Wazuh username or password.")
        else:
            print(f"⚠️ Wazuh responded with status code: {response.status_code}")
            print(response.text)
    except requests.exceptions.RequestException as e:
        print("❌ Failed to connect to Wazuh API.")
        print(f"Error: {e}")

if __name__ == "__main__":
    test_wazuh_connection()
