"""Backend data model for the Sentinel Grand Hotel operational flows."""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models


class Room(models.Model):
    STATUS_AVAILABLE = 'available'
    STATUS_OCCUPIED = 'occupied'
    STATUS_MAINTENANCE = 'maintenance'
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, 'Available'),
        (STATUS_OCCUPIED, 'Occupied'),
        (STATUS_MAINTENANCE, 'Maintenance'),
    ]

    number = models.CharField(max_length=20, unique=True)
    label = models.CharField(max_length=100)
    room_type = models.CharField(max_length=50)
    floor = models.PositiveSmallIntegerField(default=1)
    capacity = models.PositiveSmallIntegerField(default=2)
    rate = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f'{self.label} ({self.number})'


class Booking(models.Model):
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CHECKEDIN = 'checkedin'
    STATUS_CHECKEDOUT = 'checkedout'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_CHECKEDIN, 'Checked in'),
        (STATUS_CHECKEDOUT, 'Checked out'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    code = models.CharField(max_length=20, unique=True)
    guest_name = models.CharField(max_length=100)
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='bookings')
    arrive = models.DateField()
    depart = models.DateField()
    guests = models.PositiveSmallIntegerField(default=1)
    channel = models.CharField(max_length=50, default='الاستقبال')
    coupon = models.CharField(max_length=30, blank=True)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    room_total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    created_at = models.DateTimeField(auto_now_add=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_out_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def nights(self):
        return (self.depart - self.arrive).days

    @property
    def extras_total(self):
        orders = sum((order.total for order in self.orders.all()), Decimal('0'))
        services = sum((service.charge for service in self.services.all()), Decimal('0'))
        return orders + services

    @property
    def grand_total(self):
        return self.room_total + self.extras_total

    @property
    def paid_total(self):
        return sum((payment.amount for payment in self.payments.all()), Decimal('0'))

    @property
    def balance(self):
        return self.grand_total - self.paid_total

    def clean(self):
        if self.arrive and self.depart and self.depart <= self.arrive:
            raise ValidationError('Departure date must be after arrival date.')
        if self.guests and self.room_id and self.guests > self.room.capacity:
            raise ValidationError('Guest count exceeds room capacity.')
        if self.status in (self.STATUS_CONFIRMED, self.STATUS_CHECKEDIN):
            overlapping = Booking.objects.filter(
                room_id=self.room_id,
                arrive__lt=self.depart,
                depart__gt=self.arrive,
                status__in=[self.STATUS_CONFIRMED, self.STATUS_CHECKEDIN],
            )
            if self.pk:
                overlapping = overlapping.exclude(pk=self.pk)
            if overlapping.exists():
                raise ValidationError('This room is already booked for overlapping dates.')

    def save(self, *args, **kwargs):
        self.full_clean(exclude=['room_total'])
        if not self.room_total:
            self.room_total = max(self.nights, 1) * self.room.rate - self.discount
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.code} — {self.guest_name}'


class Payment(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.booking.code}: {self.amount}'


class MenuItem(models.Model):
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50, default='MAIN')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    available = models.BooleanField(default=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return self.name


class Order(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='orders')
    items = models.TextField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.booking.code}: {self.items}'


class InventoryItem(models.Model):
    name = models.CharField(max_length=100, unique=True)
    quantity = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=20, default='وحدة')
    min_level = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.quantity})'


class ServiceRequest(models.Model):
    TYPES = {
        'laundry': {'label': 'غسيل الملابس', 'options': [
            ('غسيل عادي', Decimal('35.00')),
            ('غسيل سريع', Decimal('60.00')),
            ('كي الملابس', Decimal('20.00')),
        ]},
        'jacuzzi': {'label': 'جاكوزي وسبا', 'options': [
            ('جلسة جاكوزي 30 دقيقة', Decimal('120.00')),
            ('مساج استرخائي', Decimal('180.00')),
            ('باقة سبا كاملة', Decimal('290.00')),
        ]},
        'transport': {'label': 'النقل', 'options': [
            ('نقل من المطار', Decimal('90.00')),
            ('نقل إلى المطار', Decimal('90.00')),
            ('سيارة خاصة بالساعة', Decimal('150.00')),
        ]},
        'entertainment': {'label': 'الترفيه', 'options': [
            ('تذكرة صالة الألعاب', Decimal('50.00')),
            ('عرض مسائي', Decimal('110.00')),
            ('حجز مطعم VIP', Decimal('200.00')),
        ]},
    }
    STATUS_SCHEDULED = 'scheduled'
    STATUS_DONE = 'done'
    STATUS_CHOICES = [
        (STATUS_SCHEDULED, 'مجدولة'),
        (STATUS_DONE, 'مكتملة'),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='services')
    kind = models.CharField(max_length=30)
    option = models.CharField(max_length=100)
    scheduled_at = models.DateTimeField()
    charge = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_SCHEDULED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.booking.code}: {self.option}'


class AuditEvent(models.Model):
    action = models.CharField(max_length=100)
    detail = models.CharField(max_length=255, blank=True)
    at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-at']

    def __str__(self):
        return self.action
