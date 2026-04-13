from django.urls import path
from . import views

urlpatterns = [
    path('get_response/', views.get_response, name='get_response'),
    path('gov-dashboard/', views.gov_dashboard, name='gov_dashboard'),
    path('api/reports/', views.api_reports, name='api_reports'),
    path('api/update-status/', views.api_update_status, name='api_update_status'),
]