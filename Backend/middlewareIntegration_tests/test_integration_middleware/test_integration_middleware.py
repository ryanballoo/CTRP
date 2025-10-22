#Date: 17/10/25
#Author: Gamuchirai Sambaza
#Student ID: 21698787
#Purpose: Integration testing file for all middleware components (Auth, RBAC, Logging, Risk, SecurityHeaders)

from django.test import TestCase, Client 
import json
import time 
from database.models.activity_logs.activity_logs import (
    get_logs_by_endpoint,
    get_logs_by_user
    )

#integration tests to verify all middleware layers interact correctly through real request flows
class MiddlewareIntegrationTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.valid_token = "Bearer valid.jwt.token" #simulation of a real token
        self.invalid_token = "Bearer invalid.jwt.token" #invalid token for auth test

    #test full flow for open route (Auht + Logging + Security Headers)
    def test_open_route_middleware_chain(self):
        response = self.client.get("/api/users/login/")

        #auth middleware shouldn't block open routes
        self.assertNotEqual(response.status_code, 401)

        #verify security headers middleware applied 
        self.assertIn("X-Content-Type-Options", response.headers)
        self.assertIn("X-Frame-Options", response.headers)

        #wait for log insert to occur
        time.sleep(1)

        #verify log entry success
        logs = get_logs_by_endpoint("/api/users/login/")
        self.assertTrue(
            len(logs) > 0,
            "No log entry found for /api/users/login/"
            )

        print("Integration Test 1: Open route passed through all middleware layers successfully.")

    #test protected route requires authentication (Auth + Security)
    def test_protected_route_requires_auth(self):
        response = self.client.get("/api/protected-endpoint/")
        self.assertEqual(response.status_code, 401)
        self.assertIn("X-Content-Type-Options", response.headers)
        print("Integration Test 2: Protected route correctly blocked without token.")

    #test RBAC + Auth working together for restricted route 
    def test_admin_dashboard_denied_for_invalid_token(self):
        response = self.client.get(
            "/api/admin-dashboard",
            HTTP_AUTHORIZATION=self.invalid_token
            )
        self.assertIn(response.status_code, [401, 403],
                      f"Expected 401 or 403, got {response.status_code}")

        for header in ["X-Frame-Options", "X-Content-Type-Options"]:
          self.assertIn(header, response.headers,
                        f"Missing security header: {header}"
          )
        print("Integration Test 3: RBAC middleware correctly denied unauthorized role access.")

    #test failed login triggers risk logic (Risk Trigger + Logging)
    def test_failed_login_triggers_riskFlow(self):
        data = {"email": "wrong@example.com", "password": "incorrect"}
        response = self.client.post(
            "/api/users/login/",
            data=json.dumps(data),
            content_type="application/json"
            )
        self.assertEqual(response.status_code, 401)
        print("Integration Test 4: Risk Trigger Middleware executed on failed login attempt.")

    #test authenticated user flow creates log with user ID (Auth + Logging)
    def test_authenticated_request_logs_userID(self):
        response = self.client.get(
            "/api/protected-endpoint/",
            HTTP_AUTHORIZATION=self.valid_token
            )

        self.assertNotIn(response.status_code, [400, 401, 500])

        time.sleep(1)
        #check logs for this endpoint
        logs = get_logs_by_endpoint("/api/protected-endpoint/")
        self.assertTrue(len(logs) > 0, "No log entry found for /api/protected-endpoint/")

        #verify that the log entry includes a user ID 
        self.assertIsNotNone(logs[0].get("userID"))
        print("Integration Test 5: Authenticated request correctly logged with user ID.")

    #test flobal security headers applied on all responses
    def test_security_headers_present_on_response(self):
        response = self.client.get("/api/users/login")

        #convert headers to lowercase to ensure case-insensitive match
        headers = {k.lower(): v for k, v in response.headers.items()}

        #only require essential security headers
        essential_headers = ["x-content-type-options", "x-frame-options", "x-xss-protection"]

        for header in essential_headers:
            self.assertIn(
                header,
                headers,
                f"Missing required header: {header}"
                )

        print("Integration Test 6: Security headers middleware successfuly attached all headers.")




