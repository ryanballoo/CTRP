# Backend/Security_Tools/keycloak_config.py

import os
from keycloak import KeycloakOpenID, KeycloakAdmin

# ========== EXISTING CODE (keep this) ==========
KEYCLOAK_SERVER_URL = "http://localhost:8080"
KEYCLOAK_REALM = "CTRP-realm"
KEYCLOAK_CLIENT_ID = "ctrp-backend"
KEYCLOAK_CLIENT_SECRET_KEY = "qaVK2QaUo3l3o969BuFkU4zGD3qpYoUY"

keycloak_openid = KeycloakOpenID(
    server_url=KEYCLOAK_SERVER_URL,
    client_id=KEYCLOAK_CLIENT_ID,
    realm_name=KEYCLOAK_REALM,
    client_secret_key=KEYCLOAK_CLIENT_SECRET_KEY,
)

# ========== NEW CODE (add this) ==========
keycloak_admin = KeycloakAdmin(
    server_url=KEYCLOAK_SERVER_URL,
    username="cybernest-admin",
    password="cybernest123",
    realm_name=KEYCLOAK_REALM,
    verify=True
)

def create_user_in_keycloak(email, password):
    """
    Create a user in Keycloak with TOTP (MFA) requirement.
    Returns Keycloak user_id on success, None on failure.
    """
    try:
        user_id = keycloak_admin.create_user({
            "email": email,
            "username": email,  # Using email as username
            "enabled": True,
            "emailVerified": False,  # Set to True if you don't want email verification
            "credentials": [{
                "type": "password",
                "value": password,
                "temporary": False
            }],
            "requiredActions": ["CONFIGURE_TOTP"]  # Forces user to set up TOTP on first login
        })
        print(f"✅ Created Keycloak user: {email} (ID: {user_id})")
        return user_id
    except Exception as e:
        print(f"❌ Failed to create Keycloak user {email}: {e}")
        return None