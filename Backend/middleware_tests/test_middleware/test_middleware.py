#Date started: 30/09/2025 
#Author: Gamuchirai Sambaza
#Student ID: 21698787
#Purpose: Testing units for middleware using Django Test Client

from django.test import TestCase, Client
from utils.jwt_service import create_token
from database.models.activity_logs import activity_logs
import json
import logging

#configure logging for the tests
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

class MiddlewareTests(TestCase):
    def setUp(self):
        self.client = Client()

        #dummy jwt token for testing protected routes 
        self.valid_token = "Bearer dummy.jwt.token"
        self.invalid_token = "Bearer invalid.token"

        #create a valid token for the wrong role
        self.user_token = f"Bearer {create_token(user_id='U123', role='USER', expires_hours=1)}"

    #AUTHENTICATION MIDDLEWARE 
    def test_open_route_skips_auth(self):
        response = self.client.post(
            "/api/users/login/",
            data=json.dumps({"email": "admin@example.com", "password": "Admin123!"}),
            content_type="application/json"
            )
        self.assertNotEqual(response.status_code, 401) #should not be blocked
        logger.debug(f"[AUTH] GET /api/users/login/ -> Status {response.status_code}")

    def test_protected_route_requires_auth(self):
        response = self.client.get("/api/protected-endpoint/")
        self.assertEqual(response.status_code, 401) #blocked without token 
        logger.debug(f"[AUTH] GET /api/protected-endpoint/ -> Status {response.status_code}")

    #RBAC MIDDLEWARE
    def test_rbac_blocks_wrong_role(self):

        #should return 403 if role is not allowed for this endpoint
        response = self.client.get(
            "/api/admin-dashboard/",
            HTTP_AUTHORIZATION=self.user_token
            )
        self.assertEqual(response.status_code, 403) # Forbidden
        logger.debug(f"[RBAC] GET /api/admin-dashboard/ with prohibited role -> Status {response.status_code}")

    #LOGGING MIDDLEWARE
    def test_logging_middleware_creates_log(self):

        #ensure log entry is created for the incoming request
        payload = {"email": "admin@example.com", "password": "Admin123!"}

        response = self.client.post(
            "/api/users/login",
            data=json.dumps(payload),
            content_type="application/json"
            )

        self.assertIn(response.status_code, [200, 401])
        logger.debug(f"[LOGGING] GET /api/users/login/ -> Status {response.status_code}")
        logger.debug(f"[LOGGING] Response content: {response.content}")

        #confirm log creation in MongoDB
     
        log_entry = activity_logs.logs.find_one({"endpoint": "/api/users/login"})
        self.assertIsNotNone(log_entry, "No log entry created for /api/users/login")

    #RISK TRIGGER MIDDLEWARE
    def test_risk_trigger_applies_on_failed_login(self):
        response = self.client.post(
            "/api/users/login/",
            data=json.dumps({"email": "wrong@example.com", "password": "bad"}),
            content_type="application/json"
            )
        #expect 401 unauthorized
        self.assertEqual(response.status_code, 401)
        logger.debug(f"[RISK] POST /api/users/login/ -> Status {response.status_code}")
        logger.debug(f"[RISK] Request body: {{'email': 'wrong@example.com', 'password': 'bad'}}")
        

    #SECURITY HEADERS MIDDLEWARE
    def test_security_headers_are_present(self):
        response = self.client.get("/api/users/login/")
        self.assertIn("X-Content-Type-Options", response.headers)
        self.assertIn("X-Frame-Options", response.headers)
        logger.debug(f"[SECURITY] GET /api/users/login/ -> Headers {response.headers}")
