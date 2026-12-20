from django.contrib import admin

from .models import Studnet


@admin.register(Studnet)
class StudnetAdmin(admin.ModelAdmin):
    list_display = ('ID', 'name', 'national_id', 'email', 'age')
    search_fields = ('name', 'national_id', 'email')
    list_filter = ('age',)
