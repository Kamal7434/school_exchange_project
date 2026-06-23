# materials/admin.py
from django.contrib import admin
from .models import Category, Material

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'category', 'condition', 'date_posted')
    list_filter = ('category', 'condition', 'date_posted')
    search_fields = ('title', 'description', 'owner__username')
    readonly_fields = ('date_posted',)
    date_hierarchy = 'date_posted'