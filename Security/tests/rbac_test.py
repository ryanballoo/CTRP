import casbin

# Load Casbin model & policy
e = casbin.Enforcer("C:\\Users\\suvin\\Capstone\\dubai-t3-team-1\\Security\\rbac\\rbac_model.conf", "C:\\Users\\suvin\\Capstone\\dubai-t3-team-1\\Security\\rbac\\rbac_policy.csv")

print("---- RBAC Test ----")

# Test Alice (admin)
print("Alice accessing admin_dashboard:", e.enforce("alice", "admin_dashboard", "access"))  # True
print("Alice accessing user_dashboard:", e.enforce("alice", "user_dashboard", "access"))    # False

# Test Bob (user)
print("Bob accessing user_dashboard:", e.enforce("bob", "user_dashboard", "access"))        # True
print("Bob accessing admin_dashboard:", e.enforce("bob", "admin_dashboard", "access"))      # False
