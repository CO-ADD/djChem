"""
Django settings for djCHEM project.

"""

import os,sys
from pathlib import Path
from datetime import timedelta
import psycopg2.extensions


print(f"Project: djCHEM ")

#======================================================================
# Define Version 
#======================================================================
#DEVELOPMENT=None
DEVELOPMENT='Schlern'
VERSION = '0.1.0'
DEBUG = True

if DEVELOPMENT:
    VERSION = f'Dev ({VERSION})'
    DEBUG = True

    DB_NAME = os.environ.get('db_name') or 'chemdb'
    DB_USER = os.environ.get('db_usr') or 'chemdb'
    DB_PASSWD = os.environ.get('password') or 'chemdb'
    PG_ENGINE = 'django.db.backends.postgresql_psycopg2'

    if DEVELOPMENT == 'Schlern':
        HOST_NAME = 'schlern'
        ALLOWED_HOSTS = ["0.0.0.0", "schlern", "localhost", "127.0.0.1"]        
        DBHOST_NAME = HOST_NAME
    elif DEVELOPMENT == 'Calc':
        HOST_NAME = 'imb-coadd-calc.imb.uq.edu.au'
        ALLOWED_HOSTS = ["0.0.0.0", "imb-coadd-calc.imb.uq.edu.au", "localhost", "127.0.0.1"]
        DBHOST_NAME = HOST_NAME
        

# Build paths inside the project like this: BASE_DIR / 'subdir'.
#--------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
#--------------------------------------------------------------------
SECRET_KEY = 'django-insecure-#$34$_)0$79ey2s(yn0-)o+8(xp^r*eu$6%8t17lgpno7610f-'

# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',   
    "django.contrib.postgres",
    'django_rdkit',
    'django_filters',
    # 'crispy_forms',
    # 'crispy_bootstrap5',
    # 'dbbackup',
    "sequences.apps.SequencesConfig",
    'apputil.apps.AppUtilConfig',
    'dcoadd.apps.dCOADDConfig',
    'dspark.apps.dSPARKConfig',
    
    'rest_framework',
    'rest_framework.authtoken',
    'formtools',
    'pgtrigger',
]

#--------------------------------------------------------------------
# Background tasks (django.tasks, Django 6.1+)
#--------------------------------------------------------------------
# Django core only ships development/test backends (Immediate/Dummy).
# For a durable queue + worker use the third-party ORM backend:
#   pip install django-tasks-db
#   python manage.py migrate              # creates django_tasks_db tables
#   python manage.py db_worker            # run the worker process
# Until django-tasks-db is installed, tasks run immediately (synchronously).
# try:
#     import django_tasks_db  # noqa: F401
#     INSTALLED_APPS.append("django_tasks_db")
#     _TASKS_BACKEND = "django_tasks_db.DatabaseBackend"
# except ImportError:
#     _TASKS_BACKEND = "django.tasks.backends.immediate.ImmediateBackend"

# TASKS = {
#     "default": {
#         "BACKEND": _TASKS_BACKEND,
#         "QUEUES": ["default"],
#     }
# }

#--------------------------------------------------------------------
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ]
}

#--------------------------------------------------------------------
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=5),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': False,
    'USER_ID_FIELD': 'username',  # Update this line to use the 'username' field as the user identifier
    'USER_ID_CLAIM': 'user_id',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'JTI_CLAIM': 'jti',
    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=5),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=1),
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'djCHEM.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'djCHEM.wsgi.application'


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.1/howto/static-files/
STATIC_URL = 'static/'
STATICFILES_DIRS=[os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR.parent, 'static')

# Database
# https://docs.djangoproject.com/en/4.1/ref/settings/#databases
#--------------------------------------------------------------------
print(f"Database Name: {DB_NAME}@{HOST_NAME} ")

DATABASES = {
    'default': {
        "ENGINE": PG_ENGINE,
        'OPTIONS':{'options': '-c search_path=djutil,public', 
                   'isolation_level': psycopg2.extensions.ISOLATION_LEVEL_SERIALIZABLE,},
        'NAME': DB_NAME,'USER': DB_USER, 'PASSWORD':DB_PASSWD,
        'HOST': HOST_NAME, 'PORT': '5432',
    },

    'dcoadd': {
        "ENGINE": PG_ENGINE,
        'OPTIONS':{'options': '-c search_path=coadd,djutil,public', 
                   'isolation_level': psycopg2.extensions.ISOLATION_LEVEL_SERIALIZABLE,},
        'NAME': DB_NAME,'USER': DB_USER, 'PASSWORD':DB_PASSWD,
        'HOST': HOST_NAME, 'PORT': '5432',
    },
    'dspark': {
        "ENGINE": PG_ENGINE,
        'OPTIONS':{'options': '-c search_path=spark,djutil,public', 
                   'isolation_level': psycopg2.extensions.ISOLATION_LEVEL_SERIALIZABLE,},
        'NAME': DB_NAME,'USER': DB_USER, 'PASSWORD':DB_PASSWD,
        'HOST': HOST_NAME, 'PORT': '5432',
    },
}

DATABASE_ROUTERS = ['djCHEM.routers.DatabaseRouter',]

# Password validation
# https://docs.djangoproject.com/en/5.1/ref/settings/#auth-password-validators
AUTH_USER_MODEL = 'apputil.ApplicationUser'

AUTH_PASSWORD_VALIDATORS = [
    { 'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',},
    { 'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',},
    { 'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',},
    { 'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',},
]

# Internationalization
# https://docs.djangoproject.com/en/4.1/topics/i18n/
#--------------------------------------------------------------------
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Australia/Brisbane'
USE_I18N = True
USE_TZ = True
DATE_FORMAT = "d-m-Y"
USE_L10N = False

# Default primary key field type
# https://docs.djangoproject.com/en/5.1/ref/settings/#default-auto-field

LOGOUT_REDIRECT_URL="/"
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# RDKit Settings
#--------------------------------------------------------------------
DJANGO_RDKIT_MOL_SERIALIZATION = "TEXT"

# Logging
#--------------------------------------------------------------------
# LOGGING = {
#     "version": 1,  # the dictConfig format version
#     "disable_existing_loggers": False,  # retain the default loggers
#     "level": "INFO",
# }