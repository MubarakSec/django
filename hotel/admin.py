from django.contrib import admin

from .models import (
    AuditEvent,
    Booking,
    InventoryItem,
    MenuItem,
    Order,
    Payment,
    Room,
    ServiceRequest,
)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('number', 'label', 'room_type', 'floor', 'capacity', 'rate', 'status')
    list_filter = ('status', 'floor')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('code', 'guest_name', 'room', 'arrive', 'depart', 'status', 'grand_total', 'balance')
    search_fields = ('code', 'guest_name')
    list_filter = ('status',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('booking', 'amount', 'method', 'created_at')


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'available')
    list_filter = ('category',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('booking', 'items', 'total', 'created_at')


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'quantity', 'unit', 'min_level')


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ('booking', 'kind', 'option', 'scheduled_at', 'charge', 'status')
    list_filter = ('kind', 'status')


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ('action', 'detail', 'at')
