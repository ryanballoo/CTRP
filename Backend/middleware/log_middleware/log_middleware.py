#Author: Gamuchirai Sambaza
#StudentID: 21698787
#Date started: 16/09/2025
#Purpose: Logging middleware code to log incoming HTTP requests and record metadata

import datetime
from operator import methodcaller
from django.utils.deprecation import MiddlewareMixin
from django.http import HttpRequest

#import activity_logs collection functions 
import importlib.util
import os
import sys

#path to activity_logs.py 
activity_logsPath = os.path.abspath(
      os.path.join(os.path.dirname(__file__), "..", "..", "database", "models", "activity_logs", "activity_logs.py")
    )

spec = importlib.util.spec_from_file_location("activity_logs", activity_logsPath)
activity_logs_module = importlib.util.module_from_spec(spec)
sys.modules["activity_logs"] = activity_logs_module
spec.loader.exec_module(activity_logs_module)

logRequest = activity_logs_module.create_log 


class LoggingMiddleware(MiddlewareMixin):
    
    def process_request(self, request: HttpRequest):
        try:
            method = request.method
            path = request.path_info
            ip = self.get_client_ip(request)
            timestamp = datetime.datetime.utcnow()

           
            #attach user ID
            user_id = getattr(request, "user_ctx", {}).get("user_id", None)

            #save to mongoDB via activity_logs
            logRequest(
                logID=f"LOG-{timestamp.timestamp()}",
                userID=user_id,
                method=method,
                ipAddress=ip,
                timestamp=timestamp,
                endpoint=path,
                )
           
            print(f"Logged request: {method} {path} from {ip}")

        except Exception as e:
            print(f"Logging Middleware error: {e}")

    #function to extract client IP from headers or request 
    def get_clientIP(self, request: HttpRequest) -> str:
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")

        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "unknown")



