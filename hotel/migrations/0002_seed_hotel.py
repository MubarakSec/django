from decimal import Decimal

from django.db import migrations


ROOMS = [
    ('101', 'جناح الملك 101', 'جناح ملكي', 1, 2, Decimal('850.00')),
    ('102', 'جناح الملك 102', 'جناح ملكي', 1, 2, Decimal('850.00')),
    ('103', 'غرفة ديلوكس 103', 'ديلوكس', 1, 2, Decimal('520.00')),
    ('104', 'غرفة ديلوكس 104', 'ديلوكس', 1, 2, Decimal('520.00')),
    ('201', 'جناح الإمبراطور 201', 'جناح إمبراطوري', 2, 4, Decimal('1200.00')),
    ('202', 'جناح الإمبراطور 202', 'جناح إمبراطوري', 2, 4, Decimal('1200.00')),
    ('203', 'غرفة مزدوجة 203', 'مزدوجة', 2, 2, Decimal('420.00')),
    ('204', 'غرفة مزدوجة 204', 'مزدوجة', 2, 2, Decimal('420.00')),
    ('301', 'غرفة مفردة 301', 'مفردة', 3, 1, Decimal('300.00')),
    ('302', 'غرفة مفردة 302', 'مفردة', 3, 1, Decimal('300.00')),
    ('303', 'جناح العائلة 303', 'جناح عائلي', 3, 4, Decimal('950.00')),
]

MENU = [
    ('شوربة كريمة الفطر', 'STARTER', Decimal('35.00')),
    ('سلطة القصر', 'STARTER', Decimal('42.00')),
    ('ستيك ريشتو', 'MAIN', Decimal('145.00')),
    ('كبسة الملك', 'MAIN', Decimal('95.00')),
    ('باستا البحر', 'MAIN', Decimal('88.00')),
    ('تيراميسو', 'DESSERT', Decimal('38.00')),
    ('عصير مانجو طازج', 'DRINK', Decimal('24.00')),
    ('قهوة عربية', 'DRINK', Decimal('18.00')),
]

INVENTORY = [
    ('لحوم جودة ممتازة', 40, 'كجم', 15),
    ('خضروات طازجة', 60, 'كجم', 20),
    ('منتجات الألبان', 35, 'علبة', 10),
    ('مشروبات غازية', 80, 'علبة', 20),
    ('مناشف فندقية', 120, 'قطعة', 30),
]


def seed(apps, schema_editor):
    Room = apps.get_model('hotel', 'Room')
    MenuItem = apps.get_model('hotel', 'MenuItem')
    InventoryItem = apps.get_model('hotel', 'InventoryItem')
    for number, label, kind, floor, capacity, rate in ROOMS:
        Room.objects.get_or_create(
            number=number,
            defaults={
                'label': label, 'room_type': kind, 'floor': floor,
                'capacity': capacity, 'rate': rate,
            },
        )
    for name, category, price in MENU:
        MenuItem.objects.get_or_create(name=name, defaults={'category': category, 'price': price})
    for name, quantity, unit, min_level in INVENTORY:
        InventoryItem.objects.get_or_create(
            name=name,
            defaults={'quantity': quantity, 'unit': unit, 'min_level': min_level},
        )


def unseed(apps, schema_editor):
    Room = apps.get_model('hotel', 'Room')
    MenuItem = apps.get_model('hotel', 'MenuItem')
    InventoryItem = apps.get_model('hotel', 'InventoryItem')
    Room.objects.filter(number__in=[r[0] for r in ROOMS]).delete()
    MenuItem.objects.filter(name__in=[m[0] for m in MENU]).delete()
    InventoryItem.objects.filter(name__in=[i[0] for i in INVENTORY]).delete()


class Migration(migrations.Migration):
    dependencies = [('hotel', '0001_initial')]
    operations = [migrations.RunPython(seed, unseed)]
