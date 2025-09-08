#MongoDB connection settings 
MONGO_URI="mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/"
MONGO_DB_NAME="ctrp_db"

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',

    #Custom Middleware
    'middleware.authentication.AuthenticationMiddleware',
    'middleware.role_access.RoleBasedAccessMiddleware',
    'middleware.logging_middleware.LoggingMiddleware',
    'middleware.risk_trigger.RiskTriggerMiddleware',
    'middleware.security_headers.SecurityHeadersMiddleware',
]

PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
]

<<<<<<< Updated upstream

=======
>>>>>>> Stashed changes
