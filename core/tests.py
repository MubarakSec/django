from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Department, Designation, Employee, Leave, LeaveType


class DepartmentViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='tester', password='testpass123'
        )
        self.client.force_login(self.user)

    def test_manage_department_lists_departments(self):
        Department.objects.create(name='Quality Assurance', short_name='QA')
        response = self.client.get(reverse('core:manage_department'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Quality Assurance')
        self.assertContains(response, 'QA')

    def test_add_department(self):
        response = self.client.post(
            reverse('core:add_department'),
            {'name': 'Finance', 'short_name': 'FIN'},
        )
        self.assertRedirects(response, reverse('core:manage_department'))
        self.assertTrue(
            Department.objects.filter(name='Finance', short_name='FIN').exists()
        )

    def test_add_department_rejects_duplicates(self):
        Department.objects.create(name='Finance', short_name='FIN')
        response = self.client.post(
            reverse('core:add_department'),
            {'name': 'Finance', 'short_name': 'FIN'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already exists')
        self.assertEqual(Department.objects.filter(name='Finance').count(), 1)

    def test_edit_department(self):
        department = Department.objects.create(name='Finance', short_name='FIN')
        response = self.client.post(
            reverse('core:edit_department', args=[department.pk]),
            {'name': 'Finance & Accounting', 'short_name': 'FINA'},
        )
        self.assertRedirects(response, reverse('core:manage_department'))
        department.refresh_from_db()
        self.assertEqual(department.name, 'Finance & Accounting')
        self.assertEqual(department.short_name, 'FINA')

    def test_delete_department_requires_post(self):
        department = Department.objects.create(name='Temp', short_name='TMP')

        self.client.get(reverse('core:delete_department', args=[department.pk]))
        self.assertTrue(Department.objects.filter(pk=department.pk).exists())

        self.client.post(reverse('core:delete_department', args=[department.pk]))
        self.assertFalse(Department.objects.filter(pk=department.pk).exists())

    def test_manage_dept_redirects_to_manage_department(self):
        response = self.client.get(reverse('core:manage_dept'))
        self.assertRedirects(response, reverse('core:manage_department'))


class AuthTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='tester', password='testpass123'
        )

    def test_anonymous_user_is_redirected_to_login(self):
        url = reverse('core:manage_department')
        response = self.client.get(url)
        self.assertRedirects(response, f'{reverse("core:login")}?next={url}')

    def test_login_and_logout(self):
        response = self.client.post(
            reverse('core:login'),
            {'username': 'tester', 'password': 'testpass123'},
        )
        self.assertRedirects(response, reverse('core:dashboard'))

        response = self.client.post(reverse('core:logout'))
        self.assertRedirects(response, reverse('core:login'))


class DesignationViewsTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='tester', password='testpass123')
        self.client.force_login(user)

    def test_add_and_list_designation(self):
        response = self.client.post(
            reverse('core:add_designation'),
            {'name': 'QA Engineer', 'description': 'Tests things'},
        )
        self.assertRedirects(response, reverse('core:manage_designation'))
        response = self.client.get(reverse('core:manage_designation'))
        self.assertContains(response, 'QA Engineer')

    def test_edit_designation(self):
        designation = Designation.objects.create(name='QA Engineer', description='Tests')
        response = self.client.post(
            reverse('core:edit_designation', args=[designation.pk]),
            {'name': 'QA Lead', 'description': 'Tests more'},
        )
        self.assertRedirects(response, reverse('core:manage_designation'))
        designation.refresh_from_db()
        self.assertEqual(designation.name, 'QA Lead')


class LeaveTypeViewsTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='tester', password='testpass123')
        self.client.force_login(user)

    def test_add_and_list_leave_type(self):
        response = self.client.post(
            reverse('core:add_leave_type'),
            {'name': 'Study Leave', 'description': 'For exams', 'days_allowed': 7},
        )
        self.assertRedirects(response, reverse('core:manage_leave_type'))
        response = self.client.get(reverse('core:manage_leave_type'))
        self.assertContains(response, 'Study Leave')
        self.assertContains(response, '7')


class EmployeeViewsTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='tester', password='testpass123')
        self.client.force_login(user)
        self.department = Department.objects.create(name='Quality Assurance', short_name='QA')
        self.designation = Designation.objects.create(name='QA Engineer')

    def _payload(self, **overrides):
        payload = {
            'emp_id': 'EMP001',
            'gender': 'Male',
            'first_name': 'John',
            'middle_name': 'M',
            'last_name': 'Doe',
            'age': 30,
            'email': 'john@example.com',
            'contact': '555-0100',
            'department': self.department.pk,
            'designation': self.designation.pk,
            'status': 'Active',
        }
        payload.update(overrides)
        return payload

    def test_add_and_list_employee(self):
        response = self.client.post(reverse('core:add_employee'), self._payload())
        self.assertRedirects(response, reverse('core:manage_employee'))
        response = self.client.get(reverse('core:manage_employee'))
        self.assertContains(response, 'John M Doe')
        self.assertContains(response, 'EMP001')

    def test_edit_employee(self):
        self.client.post(reverse('core:add_employee'), self._payload())
        employee = Employee.objects.get(emp_id='EMP001')
        response = self.client.post(
            reverse('core:edit_employee', args=[employee.pk]),
            self._payload(first_name='Jane', email='jane@example.com', status='Deactivated'),
        )
        self.assertRedirects(response, reverse('core:manage_employee'))
        employee.refresh_from_db()
        self.assertEqual(employee.first_name, 'Jane')
        self.assertEqual(employee.status, 'Deactivated')

    def test_department_in_use_cannot_be_deleted(self):
        self.client.post(reverse('core:add_employee'), self._payload())
        self.client.post(reverse('core:delete_department', args=[self.department.pk]))
        self.assertTrue(Department.objects.filter(pk=self.department.pk).exists())


class LeaveWorkflowTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='tester', password='testpass123')
        self.client.force_login(user)
        department = Department.objects.create(name='Quality Assurance', short_name='QA')
        designation = Designation.objects.create(name='QA Engineer')
        self.employee = Employee.objects.create(
            emp_id='EMP001', first_name='John', last_name='Doe', gender='Male',
            age=30, email='john@example.com', contact='555-0100',
            department=department, designation=designation,
        )
        self.leave_type = LeaveType.objects.create(name='Study Leave', days_allowed=5)

    def test_apply_leave(self):
        response = self.client.post(reverse('core:apply_leave'), {
            'employee': self.employee.pk,
            'leave_type': self.leave_type.pk,
            'from_date': '2026-01-05',
            'to_date': '2026-01-07',
            'reason': 'Exams',
        })
        self.assertRedirects(response, reverse('core:leave_status'))
        leave = Leave.objects.get()
        self.assertEqual(leave.status, Leave.STATUS_PENDING)
        self.assertEqual(leave.days, 3)

    def test_apply_leave_rejects_end_before_start(self):
        response = self.client.post(reverse('core:apply_leave'), {
            'employee': self.employee.pk,
            'leave_type': self.leave_type.pk,
            'from_date': '2026-01-07',
            'to_date': '2026-01-05',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'To date cannot be before the from date.')
        self.assertFalse(Leave.objects.exists())

    def test_approve_leave(self):
        leave = Leave.objects.create(
            employee=self.employee, leave_type=self.leave_type,
            from_date=date(2026, 1, 5), to_date=date(2026, 1, 7),
        )
        response = self.client.post(
            reverse('core:leave_details', args=[leave.pk]),
            {'action': 'approve', 'remark': 'Looks good'},
        )
        self.assertRedirects(response, reverse('core:leave_details', args=[leave.pk]))
        leave.refresh_from_db()
        self.assertEqual(leave.status, Leave.STATUS_APPROVED)
        self.assertEqual(leave.remark, 'Looks good')
        self.assertIsNotNone(leave.reviewed_at)

    def test_reject_leave(self):
        leave = Leave.objects.create(
            employee=self.employee, leave_type=self.leave_type,
            from_date=date(2026, 1, 5), to_date=date(2026, 1, 7),
        )
        self.client.post(
            reverse('core:leave_details', args=[leave.pk]),
            {'action': 'reject', 'remark': 'Not enough days left'},
        )
        leave.refresh_from_db()
        self.assertEqual(leave.status, Leave.STATUS_NOT_APPROVED)

    def test_pending_page_only_lists_pending(self):
        Leave.objects.create(
            employee=self.employee, leave_type=self.leave_type,
            from_date=date(2026, 1, 5), to_date=date(2026, 1, 6),
        )
        Leave.objects.create(
            employee=self.employee, leave_type=self.leave_type,
            from_date=date(2026, 2, 5), to_date=date(2026, 2, 6),
            status=Leave.STATUS_APPROVED,
        )
        response = self.client.get(reverse('core:pending_leave'))
        self.assertEqual(len(response.context['leaves']), 1)
        self.assertEqual(response.context['leaves'][0].status, Leave.STATUS_PENDING)


class PageSmokeTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='tester', password='testpass123')
        self.client.force_login(user)

    def test_all_pages_render(self):
        pages = [
            'core:dashboard', 'core:manage_department', 'core:add_department',
            'core:manage_designation', 'core:add_designation',
            'core:manage_leave_type', 'core:add_leave_type',
            'core:manage_employee', 'core:add_employee',
            'core:apply_leave', 'core:all_leave', 'core:pending_leave',
            'core:approve_leave', 'core:not_approve_leave', 'core:leave_status',
            'core:add_user', 'core:manage_user', 'core:reports',
            'core:update', 'core:update_password', 'core:employee',
        ]
        for name in pages:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)


class UserManagementTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser(
            username='boss', email='boss@example.com', password='testpass123'
        )
        self.client.force_login(self.admin)

    def test_add_user(self):
        response = self.client.post(reverse('core:add_user'), {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john@example.com',
            'username': 'johndoe',
            'password': 'secret12345',
            'category': 'Staff',
            'is_active': 'on',
        })
        self.assertRedirects(response, reverse('core:manage_user'))
        user = get_user_model().objects.get(username='johndoe')
        self.assertTrue(user.check_password('secret12345'))
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.is_staff)

    def test_add_admin_category(self):
        self.client.post(reverse('core:add_user'), {
            'first_name': 'Ada',
            'last_name': 'Admin',
            'email': 'ada@example.com',
            'username': 'ada',
            'password': 'secret12345',
            'category': 'Admin',
            'is_active': 'on',
        })
        user = get_user_model().objects.get(username='ada')
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)

    def test_edit_user_keeps_own_account_active(self):
        response = self.client.post(reverse('core:edit_user', args=[self.admin.pk]), {
            'first_name': 'Boss',
            'last_name': 'Man',
            'email': 'boss@example.com',
            'username': 'boss',
            'password': '',
            'category': 'Staff',
            'is_active': '',
        })
        self.assertRedirects(response, reverse('core:manage_user'))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
        self.assertTrue(self.admin.is_superuser)
        self.assertTrue(self.admin.check_password('testpass123'))

    def test_cannot_delete_own_account(self):
        self.client.post(reverse('core:delete_user', args=[self.admin.pk]))
        self.assertTrue(get_user_model().objects.filter(pk=self.admin.pk).exists())


class AccountTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='tester', password='oldpass12345'
        )
        self.client.force_login(self.user)

    def test_update_profile(self):
        response = self.client.post(reverse('core:update'), {
            'first_name': 'Tess',
            'last_name': 'Ter',
            'email': 'tess@example.com',
            'username': 'tester',
        })
        self.assertRedirects(response, reverse('core:update'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Tess')
        self.assertEqual(self.user.email, 'tess@example.com')

    def test_change_password_keeps_session(self):
        response = self.client.post(reverse('core:update_password'), {
            'old_password': 'oldpass12345',
            'new_password1': 'newpass54321',
            'new_password2': 'newpass54321',
        })
        self.assertRedirects(response, reverse('core:update_password'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpass54321'))
        # Still logged in after the password change.
        self.assertEqual(self.client.get(reverse('core:update')).status_code, 200)
