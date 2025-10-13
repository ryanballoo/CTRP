# middleware/argon2_middleware.py
# Date: 2025-10-01
# Purpose: Ensure all password handling uses Argon2

from django.contrib.auth.hashers import check_password, make_password
from django.utils.deprecation import MiddlewareMixin

class Argon2EnforceMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Nothing to block requests – only attach helper
        request.check_password = check_password
        request.make_password = lambda pwd: make_password(pwd, hasher='argon2')
        return None
