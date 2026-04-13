from django.contrib import admin
from .models import GovWasteReport

@admin.register(GovWasteReport)
class GovWasteReportAdmin(admin.ModelAdmin):
    list_display = ('waste_type', 'status', 'location', 'timestamp', 'reported_by')
    list_filter = ('status', 'waste_type', 'timestamp')
    search_fields = ('waste_type', 'description', 'location')
    readonly_fields = ('timestamp',)
