# ==============================================================================
# Docker
# ==============================================================================

import os
from urllib.parse import urlparse

from .postgres_channels_cache import postgres_channel_layers, postgres_database_cache

ALLOWED_HOSTS = ['*']

database_url = os.environ.get('DATABASE_URL')
if database_url:
    parsed = urlparse(database_url)
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': parsed.path.lstrip('/'),
            'USER': parsed.username,
            'PASSWORD': parsed.password,
            'HOST': parsed.hostname,
            'PORT': parsed.port or 5432,
            'OPTIONS': {'sslmode': 'require'},
        },
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': 'tabbycat',
            'USER': 'tabbycat',
            'PASSWORD': 'tabbycat',
            'HOST': 'db',
            'PORT': 5432,  # Non-standard to prevent collisions,
        },
    }

if os.environ.get('TABBYCAT_USE_REDIS_CHANNELS_CACHE', '').lower() in ('1', 'true', 'yes'):
    redis_url = os.environ.get('REDIS_URL', 'redis://redis:6379')
    CACHES = {
        'default': {
            'BACKEND': 'django_redis.cache.RedisCache',
            'LOCATION': redis_url,
            'OPTIONS': {
                'CLIENT_CLASS': 'django_redis.client.DefaultClient',
                'SOCKET_CONNECT_TIMEOUT': 5,
                'SOCKET_TIMEOUT': 60,
            },
        },
    }
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                'hosts': [{'address': redis_url, 'socket_timeout': 10}],
                'group_expiry': 10800,
            },
        },
    }
else:
    CACHES = postgres_database_cache()
    CHANNEL_LAYERS = postgres_channel_layers(DATABASES['default'])

CSRF_TRUSTED_ORIGINS = [
    'https://nobo26.onrender.com',
]
if os.environ.get('CSRF_TRUSTED_ORIGINS'):
    extra_origins = [
        origin.strip()
        for origin in os.environ['CSRF_TRUSTED_ORIGINS'].split(',')
        if origin.strip()
    ]
    CSRF_TRUSTED_ORIGINS.extend(extra_origins)

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

email_host = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
email_port = int(os.environ.get('EMAIL_PORT', 587))
email_use_tls = os.environ.get('EMAIL_USE_TLS', 'True').lower() in ('1', 'true', 'yes')
email_host_user = os.environ.get('EMAIL_HOST_USER', '')
email_host_password = os.environ.get('EMAIL_HOST_PASSWORD', '').replace(' ', '')

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.smtp.EmailBackend',
        'OPTIONS': {
            'host': email_host,
            'port': email_port,
            'username': email_host_user,
            'password': email_host_password,
            'use_tls': email_use_tls,
        },
    },
}

if os.environ.get('DEFAULT_FROM_EMAIL'):
    DEFAULT_FROM_EMAIL = os.environ['DEFAULT_FROM_EMAIL']
elif email_host_user:
    DEFAULT_FROM_EMAIL = f'NOBO 2026 <{email_host_user}>'
