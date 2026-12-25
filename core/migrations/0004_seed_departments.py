from datetime import date

from django.db import migrations


DEPARTMENTS = [
    ('Human Resource', 'HR', date(2021, 11, 1)),
    ('Information technology', 'IT', date(2021, 11, 1)),
    ('Engineering', "ENG'G", date(2017, 11, 1)),
]


def seed_departments(apps, schema_editor):
    Department = apps.get_model('core', 'Department')
    for name, short_name, created_at in DEPARTMENTS:
        department, _ = Department.objects.get_or_create(
            name=name,
            defaults={'short_name': short_name},
        )
        # created_at is auto_now_add, so set the historical date explicitly.
        Department.objects.filter(pk=department.pk).update(created_at=created_at)


def unseed_departments(apps, schema_editor):
    Department = apps.get_model('core', 'Department')
    Department.objects.filter(name__in=[name for name, _, _ in DEPARTMENTS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_department'),
    ]

    operations = [
        migrations.RunPython(seed_departments, unseed_departments),
    ]
