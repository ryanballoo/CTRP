
from keycloak import KeycloakOpenID

KEYCLOAK_SERVER_URL = "http://localhost:8080/"
KEYCLOAK_REALM = "CTRP-realm"
KEYCLOAK_CLIENT_ID = "ctrp-backend"
KEYCLOAK_CLIENT_SECRET = "YOUR_CLIENT_SECRET"

keycloak_openid = KeycloakOpenID(
    server_url=f"{KEYCLOAK_SERVER_URL}realms/{KEYCLOAK_REALM}/protocol/openid-connect/",
    client_id=KEYCLOAK_CLIENT_ID,
    realm_name=KEYCLOAK_REALM,
    client_secret_key=KEYCLOAK_CLIENT_SECRET,
)