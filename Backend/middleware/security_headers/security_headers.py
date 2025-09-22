#Date started: 22/09/2025
#Author: Gamuchirai Sambaza
#Student ID: 21698787
#Purpose: Security headers code to protect against attacks such as XSS, X-FRAME
#Backend/middleware/security_headers.py

from django.utils.deprecation import MiddlewareMixin

class SecurityHeadersMiddleware(MiddlewareMixin):
    def process_response(self, request, response):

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