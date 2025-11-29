from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables from the correct location
load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'middleware', '.env'))

BASE_DIR = Path(__file__).resolve().parent.parent

REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'utils.jwt_auth.CustomJWTAuthentication',
    ],
    # Don't set global authentication - apply it per view as needed
    # This prevents JWT authentication from interfering with login endpoint
}

# Celery Configuration
CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TIMEZONE = 'UTC'
CELERY_ENABLE_UTC = True
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 60 * 60  # 60 minutes  
CELERY_TASK_SOFT_TIME_LIMIT = 10 * 60  # 10 minutes

# Load .env file
load_dotenv(BASE_DIR / ".env")

# Django secret key
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "change-me")

# Debug mode (convert string to bool safely)
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# MongoDB
MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME")

# Aliases for consistency across codebase
MONGO_CONNECTION_STRING = MONGO_URI
MONGO_DATABASE_NAME = MONGO_DB_NAME

# Optional flags
ENABLE_LOGGING = os.getenv("ENABLE_LOGGING", "false").lower() == "true"

# Phase 6: VPS Email Service Configuration
VPS_MAILER_URL = os.getenv("VPS_MAILER_URL", "https://security.cybernest-security.online/send-campaign")
VPS_API_KEY = os.getenv("VPS_API_KEY", "")
VPS_TIMEOUT = int(os.getenv("VPS_TIMEOUT", "30"))
VPS_RETRY_ATTEMPTS = int(os.getenv("VPS_RETRY_ATTEMPTS", "3"))

# VPS Notification Security Token
# TODO: Set SIMULATION_UPDATE_TOKEN in environment variables for production
SIMULATION_UPDATE_TOKEN = os.getenv("SIMULATION_UPDATE_TOKEN", "cybernest-secure-update-key-2025")

# Backend URL for email tracking (use ngrok URL for external access)
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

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

ALLOWED_HOSTS = ["*"]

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
    'rest_framework.authtoken',
    'corsheaders',
    'rest_framework_simplejwt',

    # Local apps
    'users',
    'tracking',
]

# Additional database configuration for concurrency
DATABASE_CONNECTION_POOL_MAX_SIZE = 1  # Limit connection pool for SQLite
DATABASE_QUERY_TIMEOUT = 60  # Query timeout in seconds


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    
    # ✅ Move your custom auth BEFORE Django's auth and role middleware
    "middleware.auth_middleware.auth_middleware.AuthenticationMiddleware",
    
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "middleware.role_access.role_access.RoleBasedAccessMiddleware",
    "middleware.log_middleware.log_middleware.LoggingMiddleware",
    "middleware.security_headers.security_headers.SecurityHeadersMiddleware",
    "middleware.risk_trigger.risk_trigger.RiskTriggerMiddleware",
    "middleware.simulation_trigger.SimulationTriggerMiddleware",
    "middleware.analytics_middleware.AnalyticsMiddleware",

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
        'OPTIONS': {
            'timeout': 60,  # Increase timeout to 60 seconds
            'init_command': """
                PRAGMA foreign_keys=ON;
                PRAGMA journal_mode=WAL; 
                PRAGMA synchronous=NORMAL;
                PRAGMA cache_size=10000;
                PRAGMA temp_store=MEMORY;
                PRAGMA busy_timeout=60000;
                PRAGMA mmap_size=268435456;
                PRAGMA wal_autocheckpoint=1000;
                PRAGMA optimize;
                PRAGMA threads=4;
            """,
        },
        'CONN_MAX_AGE': 0,  # Don't persist connections to avoid locks
        'ATOMIC_REQUESTS': False,  # Disable automatic transactions for better concurrency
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
CORS_ALLOW_ALL_ORIGINS = True  # Set to True only for development

# Request timeout settings
DATA_UPLOAD_MAX_MEMORY_SIZE = None  # Remove upload size limits
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10MB
DATA_UPLOAD_MAX_NUMBER_FIELDS = None  # Remove field limit

# Connection and request timeouts
DEFAULT_TIMEOUT = 300  # 5 minutes for general requests
LONG_RUNNING_TASK_TIMEOUT = 600  # 10 minutes for ML tasks


