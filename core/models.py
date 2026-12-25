from django.db import models

# Create your models here.
class Studnet(models.Model):
    ID=models.AutoField(primary_key=True,verbose_name='number',db_column='std_id')
    name=models.CharField(max_length=50,verbose_name='student name')
    national_id=models.BigIntegerField(unique=True,verbose_name='id_card')
    address=models.TextField()
    email=models.EmailField(unique=True)
    age=models.PositiveSmallIntegerField()
    birth_date=models.DateTimeField(auto_now_add=True)
    major = models.CharField(max_length=100, blank=True, verbose_name='major')


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='department name')
    short_name = models.CharField(max_length=20, unique=True, verbose_name='department short name')
    created_at = models.DateField(auto_now_add=True, verbose_name='creation date')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.short_name})'


class Designation(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='designation name')
    description = models.TextField(blank=True)
    created_at = models.DateField(auto_now_add=True, verbose_name='creation date')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class LeaveType(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='leave name')
    description = models.TextField(blank=True)
    days_allowed = models.PositiveSmallIntegerField(verbose_name='days allowed')
    created_at = models.DateField(auto_now_add=True, verbose_name='creation date')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Employee(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female')]
    STATUS_ACTIVE = 'Active'
    STATUS_DEACTIVATED = 'Deactivated'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_DEACTIVATED, 'Deactivated'),
    ]

    emp_id = models.CharField(max_length=20, unique=True, verbose_name='ID number')
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    age = models.PositiveSmallIntegerField()
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=20)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name='employees')
    designation = models.ForeignKey(Designation, on_delete=models.PROTECT, related_name='employees')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    created_at = models.DateField(auto_now_add=True, verbose_name='registration date')

    class Meta:
        ordering = ['first_name', 'last_name']

    @property
    def full_name(self):
        parts = [self.first_name, self.middle_name, self.last_name]
        return ' '.join(part for part in parts if part)

    def __str__(self):
        return f'{self.full_name} ({self.emp_id})'


class Leave(models.Model):
    STATUS_PENDING = 'Pending'
    STATUS_APPROVED = 'Approved'
    STATUS_NOT_APPROVED = 'Not Approved'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_NOT_APPROVED, 'Not Approved'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leaves')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT, related_name='leaves')
    from_date = models.DateField()
    to_date = models.DateField()
    reason = models.TextField(blank=True)
    remark = models.CharField(max_length=200, blank=True, verbose_name='admin remark')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    applied_at = models.DateTimeField(auto_now_add=True, verbose_name='posting date')
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-applied_at']

    @property
    def days(self):
        return (self.to_date - self.from_date).days + 1

    @property
    def status_badge_class(self):
        return {
            self.STATUS_PENDING: 'bg-info',
            self.STATUS_APPROVED: 'bg-success',
            self.STATUS_NOT_APPROVED: 'bg-danger',
        }.get(self.status, 'bg-secondary')

    def __str__(self):
        return f'{self.employee.full_name} - {self.leave_type.name} ({self.status})'