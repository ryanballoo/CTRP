#Date started: 23/09/2025 
#Author: Gamuchirai Sambaza
#Purpose: Risk trigger code to monitor incoming requests, extract user metadata 
#         and flag suspicious behaviour based on predefined rules 

import re
import datetime 
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin 

class RiskTriggerMiddleware(MiddlewareMixin):
    def process_request(self, request):
        user_id = getattr(request, "user_ctx", {}).get("user_id") #from JWT authentication middleware
        role = getattr(request, "user_ctx", {}).get("role")
        path = request.path_info
        method = request.method 
        ipAddress = request.META.get("REMOTE_ADDR", "unknown")

        #if not authenticated, skip 
        if not user_id:
            return None

        #risk scoring logic 
        risk_points = 0
        risk_reasons = []

        #example 1: suspicious endpoint access
        restricted_patterns = [
            r"^/api/admin/.*$",
            r"^/api/sensitive/.*$"
            ]
        for pattern in restricted_patterns:
                if re.match(pattern, path) and role != "admin":
                    risk_points += 40
                    risk_reasons.append("Unauthorized admin/sensitive access attempt")

        #example 2: sensitive HTTP methods 
        if method in ["DELETE", "PUT", "PATCH"] and role not in ["admin", "manager"]:
            risk_points += 25
            risk_reasons.append(f"Restricted method {method} attempted")

        #example 3: rapid-fire requests (simple demo)
        now = datetime.datetime.utcnow()
        if not hasattr(request, "_last_seen"):
            request._last_seen = now
        else:
            diff = (now - request._last_seen).total_seconds()
            if diff < 1: #less than 1 second between requests 
                risk_points += 10
                risk_reasons.append("Rapid request frequency detected")
            request._last_seen = now 

        #determine risk level 
        if risk_points >= 50:
            risk_level = "high"
            flagged = True
        elif risk_points >= 20:
            risk_level = "medium"
            flagged = False 
        else:
            risk_level = "low"
            flagged = False

        """save/update risk score in DB
        update_RiskScore(
            user_id=user_id,
            department="N/A",
            score=risk_points,
            risk_level=risk_level,
            flagged=flagged
            )
        """

        #optional: block request if HIGH risk
        if risk_level == "high":
            return JsonResponse({
            "error": "Request blocked due to high-risk activity",
            "reasons": risk_reasons}, status=403
            )

        return None 



