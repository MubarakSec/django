from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    # General
    path("", views.home, name="home"),
    path("login/", views.login, name="login"),
    path("logout/", views.logout, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("index/", views.index, name="index"),

    # Department
    path("manage_department/", views.manage_department, name="manage_department"),
    path("manage_dept/", views.manage_dept, name="manage_dept"),
    path("add_department/", views.add_department, name="add_department"),
    path("edit_department/<int:pk>/", views.edit_department, name="edit_department"),
    path("delete_department/<int:pk>/", views.delete_department, name="delete_department"),

    # Designation
    path("manage_designation/", views.manage_designation, name="manage_designation"),
    path("add_designation/", views.add_designation, name="add_designation"),
    path("edit_designation/<int:pk>/", views.edit_designation, name="edit_designation"),
    path("delete_designation/<int:pk>/", views.delete_designation, name="delete_designation"),

    # Leave type
    path("manage_leave_type/", views.manage_leave_type, name="manage_leave_type"),
    path("add_leave_type/", views.add_leave_type, name="add_leave_type"),
    path("edit_leave_type/<int:pk>/", views.edit_leave_type, name="edit_leave_type"),
    path("delete_leave_type/<int:pk>/", views.delete_leave_type, name="delete_leave_type"),

    # Employee
    path("manage_employee/", views.manage_employee, name="manage_employee"),
    path("add_employee/", views.add_employee, name="add_employee"),
    path("edit_employee/<int:pk>/", views.edit_employee, name="edit_employee"),
    path("delete_employee/<int:pk>/", views.delete_employee, name="delete_employee"),
    path("employee/", views.employee, name="employee"),

    # Leave
    path("apply_leave/", views.apply_leave, name="apply_leave"),
    path("all_leave/", views.all_leave, name="all_leave"),
    path("pending_leave/", views.pending_leave, name="pending_leave"),
    path("approve_leave/", views.approve_leave, name="approve_leave"),
    path("not_approve_leave/", views.not_approve_leave, name="not_approve_leave"),
    path("leave_status/", views.leave_status, name="leave_status"),
    path("leave_details/<int:pk>/", views.leave_details, name="leave_details"),

    # Users and other pages
    path("add_user/", views.add_user, name="add_user"),
    path("edit_user/<int:pk>/", views.edit_user, name="edit_user"),
    path("delete_user/<int:pk>/", views.delete_user, name="delete_user"),
    path("manage_user/", views.manage_user, name="manage_user"),
    path("reports/", views.reports, name="reports"),
    path("update/", views.update, name="update"),
    path("update_password/", views.update_password, name="update_password"),
]
