#Date started: 22/09/2025
#Author: Gamuchirai Sambaza
#Student ID: 21698787
#Purpose: Security headers code to protect against attacks such as XSS, X-FRAME
#Backend/middleware/security_headers.py

from django.http import JsonResponse

class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return self.add_headers(response)
    
    def process_exception(self, request, exception):
        #incase of any errors, still apply headers
        response = JsonResponse({"error": str(exception)}, status=500)
        return self.add_headers(response)

    def add_headers(self, response):
        #prevent click-jacking 
        response["X-Frame-Options"] = "DENY"

        #XSS protection 
        response["X-XSS-Protection"] = "1; mode=block"

        #Referrer Policy
        response["Referrer-Policy"] = "strict-origin-when-cross-origin"

        #Permission policy: limits access to APIs such as microphone etc.
        response["Permissions-Policy"] = ("geolocation=(), microphone(),  camera=(), payment=()")

        #Content security policy (CSP) for React + Tailwing (Frontend)
        response["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: blob:; " #allows images & local uploads
            "font-src 'self' https://fonts.gstatic.com; " #Google fonts support 
            "connect-src 'self' http://localhost:3000 https://api.example.com; " #API and development server
            "frame-ancestors 'none'; "
            )

        return response 