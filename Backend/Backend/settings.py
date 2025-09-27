from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent.parent

REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
    # Don't set global authentication - apply it per view as needed
    # This prevents JWT authentication from interfering with login endpoint
}

CELERY_BROKER_URL = 'redis://localhost:6379/0'  # or RabbitMQ
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'

# Load .env file
load_dotenv(BASE_DIR / ".env")

# Django secret key
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "change-me")

# Debug mode (convert string to bool safely)
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# MongoDB
MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME")

# Optional flags
ENABLE_LOGGING = os.getenv("ENABLE_LOGGING", "false").lower() == "true"

# At the bottom or near other core Django settings
ROOT_URLCONF = "Backend.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],  
        "APP_DIRS": True,  # important for admin templates
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",  # required by admin
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


INSTALLED_APPS = [
    # Django default apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    "channels",

    # Third-party
    'rest_framework',
    'corsheaders',
    'rest_framework_simplejwt',

    # Local apps
    'users',
]


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    # Temporarily disable CSRF for API endpoints
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",

    # Custom middleware - temporarily disabled to isolate the issue
    "middleware.auth_middleware.auth_middleware.AuthenticationMiddleware",
    "middleware.role_access.role_access.RoleBasedAccessMiddleware",
    "middleware.log_middleware.log_middleware.LoggingMiddleware",
    "middleware.security_headers.security_headers.SecurityHeadersMiddleware",
    "middleware.risk_trigger.risk_trigger.RiskTriggerMiddleware",

     #argon2 enforcement middleware
     "middleware.argon2_middleware.Argon2EnforceMiddleware",
]


PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
]


# URL prefix for static files
STATIC_URL = '/static/'


BASE_DIR = Path(__file__).resolve().parent.parent

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / "db.sqlite3",   # file will be created in project root
    }
}

ASGI_APPLICATION = "Backend.asgi.application"

# Temporary in-memory channel layer (for dev only)
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer"
    }
}

# JWT Configuration
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=24),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# CORS Configuration
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",  # React development server
    "http://127.0.0.1:3000",
]

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = False  # Set to True only for development


