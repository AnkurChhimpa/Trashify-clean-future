import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'wastemanagement.settings')
django.setup()

import google.generativeai as genai
from django.conf import settings
genai.configure(api_key=getattr(settings, 'GEMINI_API_KEY'))

for test_model in ['gemini-1.5-flash', 'gemini-1.5-pro', 'gemini-1.0-pro']:
    try:
        print(f'Testing {test_model}...')
        model = genai.GenerativeModel(test_model)
        res = model.generate_content('hello')
        print(f'SUCCESS for {test_model}: {res.text}')
    except Exception as e:
        print(f'CRASH {test_model}: {e}')
