from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from core.models import User, Country, Blog, BlogView


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'country', 'date_joined']
    list_filter = ['country', 'is_staff', 'is_superuser']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('country',)}),
    )


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'created_at']
    list_filter = ['created_at', 'author']
    search_fields = ['title', 'content']
    date_hierarchy = 'created_at'


@admin.register(BlogView)
class BlogViewAdmin(admin.ModelAdmin):
    list_display = ['blog', 'user', 'viewed_at']
    list_filter = ['viewed_at']
    date_hierarchy = 'viewed_at'
    readonly_fields = ['viewed_at']
