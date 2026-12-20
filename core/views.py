import django
from django.shortcuts import render


def home(request):
    """A tiny first view so you can see the view -> template loop working."""
    context = {
        "title": "Django is ready 🚀",
        "django_version": django.get_version(),
    }
    return render(request, "home.html", context)


def dashboard(request):
    """The Leave Management dashboard layout (extends main.html)."""
    return render(request, "dashboard.html")


def manage_dept(request):
    return render(request, "manage_dept.html")


# Pages moved from the original Leave Management folder
def add_department(request):
    return render(request, "add_department.html")

def add_designation(request):
    return render(request, "add_designation.html")

def add_employee(request):
    return render(request, "add_employee.html")

def add_leave_type(request):
    return render(request, "add_leave_type.html")

def add_user(request):
    return render(request, "add_user.html")

def all_leave(request):
    return render(request, "all_leave.html")

def apply_leave(request):
    return render(request, "apply_leave.html")

def approve_leave(request):
    return render(request, "approve_leave.html")

def employee(request):
    return render(request, "employee.html")

def index(request):
    return render(request, "index.html")

def leave_details(request):
    return render(request, "leave_details.html")

def leave_status(request):
    return render(request, "leave_status.html")

def login(request):
    return render(request, "login.html")

def manage_department(request):
    return render(request, "manage_department.html")

def manage_designation(request):
    return render(request, "manage_designation.html")

def manage_employee(request):
    return render(request, "manage_employee.html")

def manage_leave_type(request):
    return render(request, "manage_leave_type.html")

def manage_user(request):
    return render(request, "manage_user.html")

def not_approve_leave(request):
    return render(request, "not_approve_leave.html")

def pending_leave(request):
    return render(request, "pending_leave.html")

def reports(request):
    return render(request, "reports.html")

def update(request):
    return render(request, "update.html")

def update_password(request):
    return render(request, "update_password.html")
