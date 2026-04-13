import sys, os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'wastemanagement.settings')
django.setup()

import google.generativeai as genai
from django.conf import settings
genai.configure(api_key=getattr(settings, 'GEMINI_API_KEY'))

model = genai.GenerativeModel('gemini-2.0-flash')
try:
    print('Testing 2.0...')
    res = model.generate_content('hello')
    print('Result:', res.text)
except Exception as e:
    print('CRASH:', e)
