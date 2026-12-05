import os

os.environ.setdefault('TANDORA_CHANGELOG_KEY', '')

from .settings import *

TESTING = True

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3'
    }
}
DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'
RAZORPAY_KEY_ID = 'test'
RAZORPAY_SECRET = 'test'


HOST = 'http://testserver/'
SITE_ID = 1
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
