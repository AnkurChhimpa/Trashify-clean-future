#!/usr/bin/env python
import os
import sys
import django

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'wastemanagement.settings')
django.setup()

from project.models import Event, EventParticipation
from django.contrib.auth.models import User

print("=== EVENT SYSTEM TEST ===")

# Check if Event model works
print(f"Total events: {Event.objects.count()}")
print(f"Total event participations: {EventParticipation.objects.count()}")

# Check if admin user exists
admin_users = User.objects.filter(is_superuser=True)
print(f"Admin users: {admin_users.count()}")
for admin in admin_users:
    print(f"  - {admin.username}")

# List all events
events = Event.objects.all()
print(f"\nAll Events ({events.count()}):")
for event in events:
    print(f"  - {event.title} on {event.date} at {event.location}")
    participants = EventParticipation.objects.filter(event=event)
    print(f"    Participants: {participants.count()}")

print("\n=== TEST COMPLETE ===")