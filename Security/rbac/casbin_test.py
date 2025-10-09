import os
import casbin

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_CONF = os.path.join(BASE_DIR, "C:\\Users\\suvin\\Capstone\\dubai-t3-team-1\\Security\\rbac\\rbac_model.conf")
POLICY_CSV = os.path.join(BASE_DIR, "C:\\Users\\suvin\\Capstone\\dubai-t3-team-1\\Security\\rbac\\rbac_policy.csv")

e = casbin.Enforcer(MODEL_CONF, POLICY_CSV)

tests = [
    ("alice", "admin_dashboard", "access"),  
    ("bob", "user_dashboard", "access"),      
    ("alice", "user_dashboard", "access"),    
]


for role, path, act in tests:
    result = e.enforce(role, path, act)
    print(f"{role} → {path}: {'✅ ALLOWED' if result else '❌ DENIED'}")
