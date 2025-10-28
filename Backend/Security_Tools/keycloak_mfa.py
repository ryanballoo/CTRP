import os
from dotenv import load_dotenv
from keycloak import KeycloakOpenID

# Load environment variables
load_dotenv()

keycloak_openid = KeycloakOpenID(
    server_url=os.getenv("KEYCLOAK_SERVER_URL"),
    client_id=os.getenv("KEYCLOAK_CLIENT_ID"),
    realm_name=os.getenv("KEYCLOAK_REALM"),
    client_secret_key=os.getenv("KEYCLOAK_CLIENT_SECRET")
)

def verify_totp(username: str, password: str, otp_code: str) -> bool:
    """
    Verify user MFA (TOTP) against Keycloak.
    Returns True if TOTP is valid, False otherwise.
    """
    try:
        # Step 1: Try to get token with username, password, and otp
        token = keycloak_openid.token(
            username=username,
            password=password,
            totp=otp_code
        )
        return bool(token.get("access_token"))
    except Exception as e:
        print(f"❌ MFA verification failed for {username}: {e}")
        return False
