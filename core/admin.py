from django.contrib import admin

from .models import Department, Designation, Employee, Leave, LeaveType, Studnet


@admin.register(Studnet)
class StudnetAdmin(admin.ModelAdmin):
    list_display = ('ID', 'name', 'national_id', 'email', 'age')
    search_fields = ('name', 'national_id', 'email')
    list_filter = ('age',)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'short_name', 'created_at')
    search_fields = ('name', 'short_name')


@admin.register(Designation)
class DesignationAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name',)


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'days_allowed', 'created_at')
    search_fields = ('name',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('emp_id', 'full_name', 'department', 'designation', 'status')
    search_fields = ('emp_id', 'first_name', 'last_name', 'email')
    list_filter = ('department', 'designation', 'status')


@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'from_date', 'to_date', 'status', 'applied_at')
    search_fields = ('employee__first_name', 'employee__last_name', 'leave_type__name')
    list_filter = ('status', 'leave_type')
