from datetime import date

from django.db import migrations


DESIGNATIONS = [
    ('HR', 'Human Resource'),
    ('IT', 'Information technology'),
    ("ENG'G", 'Engineering'),
]

LEAVE_TYPES = [
    ('Casual Leave', 'Casual Leave', 3),
    ('Restricted Leave', 'Restricted Leave', 5),
    ('Sick Leave', 'Sick Leave', 2),
]


def seed_master_data(apps, schema_editor):
    Designation = apps.get_model('core', 'Designation')
    LeaveType = apps.get_model('core', 'LeaveType')

    for name, description in DESIGNATIONS:
        designation, _ = Designation.objects.get_or_create(
            name=name, defaults={'description': description}
        )
        Designation.objects.filter(pk=designation.pk).update(created_at=date(2021, 11, 1))

    for name, description, days_allowed in LEAVE_TYPES:
        leave_type, _ = LeaveType.objects.get_or_create(
            name=name, defaults={'description': description, 'days_allowed': days_allowed}
        )
        LeaveType.objects.filter(pk=leave_type.pk).update(created_at=date(2021, 11, 1))


def unseed_master_data(apps, schema_editor):
    Designation = apps.get_model('core', 'Designation')
    LeaveType = apps.get_model('core', 'LeaveType')
    Designation.objects.filter(name__in=[name for name, _ in DESIGNATIONS]).delete()
    LeaveType.objects.filter(name__in=[name for name, _, _ in LEAVE_TYPES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0006_designation_leavetype_employee_leave'),
    ]

    operations = [
        migrations.RunPython(seed_master_data, unseed_master_data),
    ]
