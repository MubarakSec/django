from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Booking, MenuItem, Payment, Room, ServiceRequest


class HotelPageServingTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_public_pages_render(self):
        for page in ('index.html', 'dashboard.html', 'operations-hub.html',
                     'booking-wizard.html', 'reports-workspace.html'):
            response = self.client.get(f'/hotel/{page}')
            self.assertEqual(response.status_code, 200, page)
            self.assertContains(response, 'csrf-token')
            if page in ('operations-hub.html', 'booking-wizard.html', 'reports-workspace.html'):
                self.assertContains(response, '/hotel/assets/backend.js')

    def test_leave_management_link_injected(self):
        response = self.client.get('/hotel/dashboard.html')
        self.assertContains(response, '/hotel/leave/manage_department/')
        self.assertContains(response, 'إدارة الإجازات والموظفين')

    def test_assets_served(self):
        response = self.client.get('/hotel/assets/backend.js')
        self.assertEqual(response.status_code, 200)
        self.assertIn('javascript', response['Content-Type'])

    def test_path_traversal_blocked(self):
        response = self.client.get('/hotel/../../manage.py')
        self.assertIn(response.status_code, (404, 301, 302))

    def test_all_80_html_pages_render(self):
        html_files = sorted((self.client.get('/hotel/modules.html').wsgi_request.path,))
        # Check representative pages plus every page linked from modules.html
        from pathlib import Path
        from django.conf import settings
        files = Path(settings.HOTEL_DIR).glob('*.html')
        for path in files:
            with self.subTest(page=path.name):
                response = self.client.get(f'/hotel/{path.name}')
                self.assertEqual(response.status_code, 200)


class HotelApiTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='staff', password='testpass123')
        self.client.force_login(self.user)
        self.room = Room.objects.get(number='101')
        MenuItem.objects.filter(name='ستيك ريشتو').update(price=Decimal('145.00'))

    def _booking_payload(self, **overrides):
        payload = {
            'guest': 'أحمد',
            'room': self.room.pk,
            'arrive': '2026-12-27',
            'depart': '2026-12-29',
            'guests': 2,
            'channel': 'الاستقبال',
            'coupon': '',
        }
        payload.update(overrides)
        return payload

    def test_anonymous_api_returns_401_json(self):
        anonymous = Client()
        response = anonymous.get('/hotel/api/dashboard/kpis')
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()['error'], 'يجب تسجيل الدخول أولاً')

    def test_create_booking_with_coupon(self):
        response = self.client.post('/hotel/api/bookings', self._booking_payload(coupon='WELCOME10'))
        self.assertEqual(response.status_code, 201, response.content)
        data = response.json()
        self.assertEqual(data['room_total'], '1530.00')  # 2 nights * 850 - 10%
        self.assertEqual(data['balance'], '1530.00')
        self.assertEqual(Booking.objects.get().status, Booking.STATUS_CONFIRMED)

    def test_overlapping_booking_rejected(self):
        self.client.post('/hotel/api/bookings', self._booking_payload())
        response = self.client.post('/hotel/api/bookings', self._booking_payload(guest='سارة'))
        self.assertEqual(response.status_code, 400)
        self.assertIn('already booked', response.json()['error'])
        self.assertEqual(Booking.objects.count(), 1)

    def test_checkin_checkout_and_balance_guard(self):
        created = self.client.post('/hotel/api/bookings', self._booking_payload()).json()
        pk = created['pk']

        # Cannot check out before check in
        self.assertEqual(self.client.patch(f'/hotel/api/bookings/{pk}/checkout').status_code, 409)

        self.assertEqual(self.client.patch(f'/hotel/api/bookings/{pk}/checkin').status_code, 200)
        self.room.refresh_from_db()
        self.assertEqual(self.room.status, Room.STATUS_OCCUPIED)

        # Checkout blocked while there is a balance
        response = self.client.patch(f'/hotel/api/bookings/{pk}/checkout')
        self.assertEqual(response.status_code, 409)
        self.assertIn('الرصيد', response.json()['error'])

        # Partial payment still blocked
        self.client.post('/hotel/api/payments', {'booking': created['code'], 'amount': '500', 'method': 'نقدي'})
        self.assertEqual(self.client.patch(f'/hotel/api/bookings/{pk}/checkout').status_code, 409)

        # Full payment allows checkout
        self.client.post('/hotel/api/payments', {'booking': created['code'], 'amount': '1200', 'method': 'تحويل'})
        response = self.client.patch(f'/hotel/api/bookings/{pk}/checkout')
        self.assertEqual(response.status_code, 200)
        self.room.refresh_from_db()
        self.assertEqual(self.room.status, Room.STATUS_AVAILABLE)

    def test_overpayment_rejected(self):
        created = self.client.post('/hotel/api/bookings', self._booking_payload()).json()
        response = self.client.post('/hotel/api/payments', {
            'booking': created['code'], 'amount': '99999', 'method': 'نقدي',
        })
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Payment.objects.count(), 0)

    def test_pos_order_and_service_charge_to_room(self):
        created = self.client.post('/hotel/api/bookings', self._booking_payload()).json()
        self.client.patch(f'/hotel/api/bookings/{created["pk"]}/checkin')

        item = MenuItem.objects.first()
        response = self.client.post('/hotel/api/orders', {
            'booking': created['code'], 'items': [{'id': item.pk}],
        })
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(Decimal(response.json()['total']), item.price)

        opts = self.client.get('/hotel/api/services/laundry/options').json()
        response = self.client.post('/hotel/api/services', {
            'booking': created['code'], 'type': 'laundry',
            'serviceType': opts[0]['id'], 'when': '2026-12-28T10:00',
        })
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(ServiceRequest.objects.count(), 1)

        detail = self.client.get(f'/hotel/api/bookings/{created["pk"]}').json()
        self.assertEqual(Decimal(detail['extras_total']), item.price + Decimal(opts[0]['price']))
        self.assertEqual(Decimal(detail['balance']), Decimal(created['room_total']) + item.price + Decimal(opts[0]['price']))

    def test_reports_and_csv_export(self):
        self.client.post('/hotel/api/bookings', self._booking_payload())
        report = self.client.get('/hotel/api/reports/bookings')
        self.assertEqual(report.status_code, 200)
        self.assertEqual(report.json()['count'], 1)
        csv_response = self.client.get('/hotel/api/reports/bookings/export')
        self.assertEqual(csv_response.status_code, 200)
        self.assertIn('text/csv', csv_response['Content-Type'])
        self.assertIn('أحمد', csv_response.content.decode('utf-8-sig'))

    def test_kpis_audit_and_staff(self):
        kpis = self.client.get('/hotel/api/dashboard/kpis').json()
        self.assertEqual(len(kpis['kpis']), 6)
        self.client.post('/hotel/api/bookings', self._booking_payload())
        audit = self.client.get('/hotel/api/audit/recent').json()
        self.assertTrue(any(e['action'] == 'CREATE_BOOKING' for e in audit['events']))
        staff = self.client.get('/hotel/api/staff').json()
        self.assertTrue(any(s['username'] == 'staff' for s in staff))


class HotelLeaveIntegrationTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_user(username='staff', password='testpass123')

    def test_leave_management_inside_hotel_requires_login(self):
        response = self.client.get('/hotel/leave/manage_department/')
        self.assertRedirects(response, '/login/?next=/hotel/leave/manage_department/')

    def test_shared_login_and_hotel_branding(self):
        self.client.login(username='staff', password='testpass123')
        response = self.client.get('/hotel/leave/manage_department/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'SENTINEL GRAND HOTEL')
        self.assertContains(response, '/hotel/dashboard.html')
