import os
import casbin

# ✅ Define absolute paths directly
MODEL_CONF = r"C:\Users\suvin\Capstone\dubai-t3-team-1\Security\rbac\rbac_model.conf"
POLICY_CSV = r"C:\Users\suvin\Capstone\dubai-t3-team-1\Security\rbac\rbac_policy.csv"

# ✅ Load Casbin
e = casbin.Enforcer(MODEL_CONF, POLICY_CSV)

print("---- RBAC Test ----")

# ✅ Use subjects and objects that match your policy
tests = [
    ("alice", "admin", "access"),              
    ("bob", "api/users", "access"),            
    ("chris", "reports", "access"),            
    ("dave", "training", "access"),            
    ("dave", "admin", "access"),               
]

for sub, obj, act in tests:
    result = e.enforce(sub, obj, act)
    print(f"{sub} → {obj}: {'✅ ALLOWED' if result else '❌ DENIED'}")
