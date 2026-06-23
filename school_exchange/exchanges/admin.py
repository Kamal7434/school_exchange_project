# exchanges/admin.py
from django.contrib import admin
from .models import Exchange

@admin.register(Exchange)
class ExchangeAdmin(admin.ModelAdmin):
    list_display = ('id', 'material', 'requester', 'owner', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('requester__username', 'material__title')
    readonly_fields = ('created_at', 'updated_at')