from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("manage_dept/", views.manage_dept, name="manage_dept"),
    path("add_department/", views.add_department, name="add_department"),
    path("add_designation/", views.add_designation, name="add_designation"),
    path("add_employee/", views.add_employee, name="add_employee"),
    path("add_leave_type/", views.add_leave_type, name="add_leave_type"),
    path("add_user/", views.add_user, name="add_user"),
    path("all_leave/", views.all_leave, name="all_leave"),
    path("apply_leave/", views.apply_leave, name="apply_leave"),
    path("approve_leave/", views.approve_leave, name="approve_leave"),
    path("employee/", views.employee, name="employee"),
    path("index/", views.index, name="index"),
    path("leave_details/", views.leave_details, name="leave_details"),
    path("leave_status/", views.leave_status, name="leave_status"),
    path("login/", views.login, name="login"),
    path("manage_department/", views.manage_department, name="manage_department"),
    path("manage_designation/", views.manage_designation, name="manage_designation"),
    path("manage_employee/", views.manage_employee, name="manage_employee"),
    path("manage_leave_type/", views.manage_leave_type, name="manage_leave_type"),
    path("manage_user/", views.manage_user, name="manage_user"),
    path("not_approve_leave/", views.not_approve_leave, name="not_approve_leave"),
    path("pending_leave/", views.pending_leave, name="pending_leave"),
    path("reports/", views.reports, name="reports"),
    path("update/", views.update, name="update"),
    path("update_password/", views.update_password, name="update_password"),
]
