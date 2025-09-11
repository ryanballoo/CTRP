import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")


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


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
]


