from django.urls import path

from . import api, views

urlpatterns = [
    path("", views.hotel_page, {"page": "index.html"}, name="hotel_index"),
    path("api/dashboard/kpis", api.dashboard_kpis, name="hotel_api_kpis"),
    path("api/audit/recent", api.audit_recent, name="hotel_api_audit"),
    path("api/rooms/available", api.rooms_available, name="hotel_api_rooms"),
    path("api/bookings", api.bookings, name="hotel_api_bookings"),
    path("api/bookings/<int:pk>", api.booking_detail, name="hotel_api_booking_detail"),
    path("api/bookings/<int:pk>/checkin", api.booking_checkin, name="hotel_api_checkin"),
    path("api/bookings/<int:pk>/checkout", api.booking_checkout, name="hotel_api_checkout"),
    path("api/payments", api.payments, name="hotel_api_payments"),
    path("api/invoices/<int:pk>", api.invoice, name="hotel_api_invoice"),
    path("api/menu", api.menu, name="hotel_api_menu"),
    path("api/orders", api.orders, name="hotel_api_orders"),
    path("api/inventory", api.inventory, name="hotel_api_inventory"),
    path("api/inventory/<int:pk>/restock", api.restock, name="hotel_api_restock"),
    path("api/services", api.services, name="hotel_api_services"),
    path("api/services/<str:kind>/options", api.service_options, name="hotel_api_service_options"),
    path("api/reports/<str:kind>", api.reports, name="hotel_api_reports"),
    path("api/reports/<str:kind>/export", api.reports_csv, name="hotel_api_reports_csv"),
    path("api/staff", api.staff, name="hotel_api_staff"),
    path("<path:page>", views.hotel_page, name="hotel_page"),
]
