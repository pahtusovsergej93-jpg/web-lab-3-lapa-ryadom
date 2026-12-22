import os
from pathlib import Path
BASE = Path(__file__).parent
SECRET_KEY = os.environ['DJANGO_SECRET_KEY']
DEBUG = False
ALLOWED_HOSTS = ['127.0.0.1','localhost','testserver']
DATABASES = {'default':dict(ENGINE='django.db.backends.postgresql', NAME='clinic',
    HOST='127.0.0.1', PORT=5432, USER='clinic', PASSWORD=os.environ['PGPASSWORD'])}
INSTALLED_APPS = ['django.contrib.'+a for a in ('admin','auth','contenttypes','sessions','messages','staticfiles')] + ['clinic']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware',
 'django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware',
 'django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware',
 'django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='urls'
TEMPLATES=[dict(BACKEND='django.template.backends.django.DjangoTemplates',DIRS=[BASE/'templates'],APP_DIRS=True,
 OPTIONS={'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']})]
LANGUAGE_CODE='ru'
TIME_ZONE='Europe/Moscow'
STATIC_URL='/static/'
STATICFILES_DIRS=[BASE/'sitefiles']
PASSWORD_HASHERS=['django.contrib.auth.hashers.Argon2PasswordHasher']
AUTH_USER_MODEL='clinic.User'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
SESSION_COOKIE_NAME='vet3session'
CSRF_COOKIE_NAME='vet3csrf'
