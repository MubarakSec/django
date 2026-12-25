import django
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.db.models import Count, ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import (
    DepartmentForm,
    DesignationForm,
    EmployeeForm,
    LeaveForm,
    LeaveTypeForm,
    ProfileForm,
    UserForm,
)
from .models import Department, Designation, Employee, Leave, LeaveType

User = get_user_model()


# --- Helpers ---------------------------------------------------------------------

def _add_or_edit(request, form_class, template, redirect_url, instance=None):
    """Shared add/edit flow: bind on POST, save when valid, else render the form."""
    if request.method == "POST":
        form = form_class(request.POST, instance=instance)
        if form.is_valid():
            saved = form.save()
            verb = "updated" if instance else "added"
            label = saved._meta.verbose_name.title()
            messages.success(request, f'{label} "{saved}" {verb} successfully.')
            return redirect(redirect_url)
    else:
        form = form_class(instance=instance)
    return render(request, template, {"form": form, "object": instance})


def _delete(request, obj, label, redirect_url):
    """Delete an object, reporting a friendly error if it is still referenced."""
    try:
        obj.delete()
        messages.success(request, f'{label} deleted successfully.')
    except ProtectedError:
        messages.error(request, f"{label} cannot be deleted because other records still use it.")
    return redirect(redirect_url)


# --- General pages ---------------------------------------------------------------

def home(request):
    """A tiny first view so you can see the view -> template loop working."""
    context = {
        "title": "Django is ready 🚀",
        "django_version": django.get_version(),
    }
    return render(request, "home.html", context)


def login(request):
    """Sign in with a real Django user account."""
    if request.user.is_authenticated:
        return redirect("core:dashboard")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            messages.success(request, f"Welcome back, {form.get_user().username}!")
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("core:dashboard")
    else:
        form = AuthenticationForm()

    return render(request, "login.html", {"form": form, "next": request.GET.get("next", "")})


def logout(request):
    """Log out (POST only, so a stray link can't sign you out)."""
    if request.method == "POST":
        auth_logout(request)
        messages.success(request, "You have been logged out.")
    return redirect("core:login")


@login_required
def dashboard(request):
    """The Leave Management dashboard with live counts."""
    context = {
        "employee_count": Employee.objects.count(),
        "leave_count": Leave.objects.count(),
        "approved_count": Leave.objects.filter(status=Leave.STATUS_APPROVED).count(),
        "pending_count": Leave.objects.filter(status=Leave.STATUS_PENDING).count(),
        "not_approved_count": Leave.objects.filter(status=Leave.STATUS_NOT_APPROVED).count(),
    }
    return render(request, "dashboard.html", context)


@login_required
def index(request):
    # Kept so old links keep working; the dashboard is the canonical page.
    return redirect("core:dashboard")


# --- Department ------------------------------------------------------------------

@login_required
def manage_department(request):
    departments = Department.objects.all()
    return render(request, "manage_department.html", {"departments": departments})


@login_required
def manage_dept(request):
    # Kept so old links keep working; there is only one department page.
    return redirect("core:manage_department")


@login_required
def add_department(request):
    return _add_or_edit(request, DepartmentForm, "add_department.html", "core:manage_department")


@login_required
def edit_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    return _add_or_edit(
        request, DepartmentForm, "add_department.html", "core:manage_department", instance=department
    )


@login_required
def delete_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == "POST":
        return _delete(
            request, department, f'Department "{department.name}"', "core:manage_department"
        )
    return redirect("core:manage_department")


# --- Designation -----------------------------------------------------------------

@login_required
def manage_designation(request):
    designations = Designation.objects.all()
    return render(request, "manage_designation.html", {"designations": designations})


@login_required
def add_designation(request):
    return _add_or_edit(request, DesignationForm, "add_designation.html", "core:manage_designation")


@login_required
def edit_designation(request, pk):
    designation = get_object_or_404(Designation, pk=pk)
    return _add_or_edit(
        request, DesignationForm, "add_designation.html", "core:manage_designation", instance=designation
    )


@login_required
def delete_designation(request, pk):
    designation = get_object_or_404(Designation, pk=pk)
    if request.method == "POST":
        return _delete(
            request, designation, f'Designation "{designation.name}"', "core:manage_designation"
        )
    return redirect("core:manage_designation")


# --- Leave Type ------------------------------------------------------------------

@login_required
def manage_leave_type(request):
    leave_types = LeaveType.objects.all()
    return render(request, "manage_leave_type.html", {"leave_types": leave_types})


@login_required
def add_leave_type(request):
    return _add_or_edit(request, LeaveTypeForm, "add_leave_type.html", "core:manage_leave_type")


@login_required
def edit_leave_type(request, pk):
    leave_type = get_object_or_404(LeaveType, pk=pk)
    return _add_or_edit(
        request, LeaveTypeForm, "add_leave_type.html", "core:manage_leave_type", instance=leave_type
    )


@login_required
def delete_leave_type(request, pk):
    leave_type = get_object_or_404(LeaveType, pk=pk)
    if request.method == "POST":
        return _delete(request, leave_type, f'Leave type "{leave_type.name}"', "core:manage_leave_type")
    return redirect("core:manage_leave_type")


# --- Employee --------------------------------------------------------------------

@login_required
def manage_employee(request):
    employees = Employee.objects.select_related("department", "designation")
    return render(request, "manage_employee.html", {"employees": employees})


@login_required
def add_employee(request):
    return _add_or_edit(request, EmployeeForm, "add_employee.html", "core:manage_employee")


@login_required
def edit_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    return _add_or_edit(
        request, EmployeeForm, "add_employee.html", "core:manage_employee", instance=employee
    )


@login_required
def delete_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        return _delete(request, employee, f'Employee "{employee.full_name}"', "core:manage_employee")
    return redirect("core:manage_employee")


# --- Leave -----------------------------------------------------------------------

@login_required
def apply_leave(request):
    if request.method == "POST":
        form = LeaveForm(request.POST)
        if form.is_valid():
            leave = form.save()
            messages.success(
                request, f"Leave application submitted for {leave.employee.full_name}."
            )
            return redirect("core:leave_status")
    else:
        form = LeaveForm()
    return render(request, "apply_leave.html", {"form": form})


@login_required
def all_leave(request):
    leaves = Leave.objects.select_related("employee", "leave_type")
    return render(request, "all_leave.html", {"leaves": leaves})


@login_required
def pending_leave(request):
    leaves = Leave.objects.filter(status=Leave.STATUS_PENDING).select_related("employee", "leave_type")
    return render(request, "pending_leave.html", {"leaves": leaves})


@login_required
def approve_leave(request):
    leaves = Leave.objects.filter(status=Leave.STATUS_APPROVED).select_related("employee", "leave_type")
    return render(request, "approve_leave.html", {"leaves": leaves})


@login_required
def not_approve_leave(request):
    leaves = Leave.objects.filter(status=Leave.STATUS_NOT_APPROVED).select_related("employee", "leave_type")
    return render(request, "not_approve_leave.html", {"leaves": leaves})


@login_required
def leave_status(request):
    leaves = Leave.objects.select_related("employee", "leave_type")
    return render(request, "leave_status.html", {"leaves": leaves})


@login_required
def leave_details(request, pk):
    leave = get_object_or_404(Leave.objects.select_related("employee", "leave_type"), pk=pk)

    if request.method == "POST":
        action = request.POST.get("action")
        if action in ("approve", "reject"):
            leave.status = Leave.STATUS_APPROVED if action == "approve" else Leave.STATUS_NOT_APPROVED
            leave.remark = request.POST.get("remark", "").strip()
            leave.reviewed_at = timezone.now()
            leave.save(update_fields=["status", "remark", "reviewed_at"])
            messages.success(
                request, f"Leave {leave.get_status_display().lower()} for {leave.employee.full_name}."
            )
        return redirect("core:leave_details", pk=leave.pk)

    return render(request, "leave_details.html", {"leave": leave})


# --- User accounts ---------------------------------------------------------------

@login_required
def manage_user(request):
    users = User.objects.order_by("username")
    return render(request, "manage_user.html", {"users": users})


@login_required
def add_user(request):
    if request.method == "POST":
        form = UserForm(request.POST, actor=request.user)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User "{user.username}" added successfully.')
            return redirect("core:manage_user")
    else:
        form = UserForm(actor=request.user)
    return render(request, "add_user.html", {"form": form, "object": None})


@login_required
def edit_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserForm(request.POST, instance=user, actor=request.user)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User "{user.username}" updated successfully.')
            return redirect("core:manage_user")
    else:
        form = UserForm(instance=user, actor=request.user)
    return render(request, "add_user.html", {"form": form, "object": user})


@login_required
def delete_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        if user == request.user:
            messages.error(request, "You cannot delete your own account.")
            return redirect("core:manage_user")
        return _delete(request, user, f'User "{user.username}"', "core:manage_user")
    return redirect("core:manage_user")


@login_required
def update(request):
    """Update the logged-in user's profile."""
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("core:update")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "update.html", {"form": form})


@login_required
def update_password(request):
    """Change the logged-in user's password."""
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Password updated successfully.")
            return redirect("core:update_password")
    else:
        form = PasswordChangeForm(request.user)
    return render(request, "update_password.html", {"form": form})


# --- Reports ---------------------------------------------------------------------

@login_required
def reports(request):
    status_data = {
        "labels": ["Pending", "Approved", "Not Approved"],
        "values": [
            Leave.objects.filter(status=Leave.STATUS_PENDING).count(),
            Leave.objects.filter(status=Leave.STATUS_APPROVED).count(),
            Leave.objects.filter(status=Leave.STATUS_NOT_APPROVED).count(),
        ],
    }
    type_rows = LeaveType.objects.annotate(leave_count=Count("leaves"))
    department_rows = Department.objects.annotate(
        employee_count=Count("employees", distinct=True),
        leave_count=Count("employees__leaves", distinct=True),
    )
    return render(request, "reports.html", {
        "status_data": status_data,
        "type_rows": type_rows,
        "department_rows": department_rows,
    })


# --- Pages moved from the original Leave Management folder -----------------------

@login_required
def employee(request):
    return render(request, "employee.html")
