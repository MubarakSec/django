"""JSON API backing the Sentinel Grand Hotel operational pages."""

import ast
import csv
import json
from datetime import datetime
from decimal import Decimal, InvalidOperation
from functools import wraps

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods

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

User = get_user_model()
COUPONS = {'WELCOME10': Decimal('0.10')}


def api_auth(view):
    """Require a logged-in user, returning JSON instead of a redirect for fetch()."""
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {'error': 'يجب تسجيل الدخول أولاً', 'login_url': '/hotel/leave/login/'},
                status=401,
            )
        return view(request, *args, **kwargs)
    return wrapped


def _audit(request, action, detail=''):
    AuditEvent.objects.create(
        action=action,
        detail=f'{request.user.username}: {detail}' if detail else request.user.username,
    )


def _decimal(value, default=None):
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return default


def _find_booking(value):
    """Look up a booking by numeric id or by its code."""
    if str(value).isdigit():
        booking = Booking.objects.filter(pk=int(value)).first()
        if booking:
            return booking
    return Booking.objects.filter(code=str(value)).first()


def booking_json(booking):
    return {
        'id': booking.code,
        'pk': booking.pk,
        'code': booking.code,
        'guest': booking.guest_name,
        'guest_name': booking.guest_name,
        'room': booking.room.label,
        'room_number': booking.room.number,
        'arrive': booking.arrive.isoformat(),
        'depart': booking.depart.isoformat(),
        'guests': booking.guests,
        'channel': booking.channel,
        'coupon': booking.coupon,
        'discount': str(booking.discount),
        'room_total': str(booking.room_total),
        'extras_total': str(booking.extras_total),
        'grand_total': str(booking.grand_total),
        'paid_total': str(booking.paid_total),
        'balance': str(booking.balance),
        'status': booking.status,
        'created_at': booking.created_at.isoformat(),
    }


@api_auth
@require_GET
def dashboard_kpis(request):
    kpis = [
        {'label': 'الحجوزات المؤكدة', 'value': Booking.objects.filter(status=Booking.STATUS_CONFIRMED).count()},
        {'label': 'النزلاء المقيمون', 'value': Booking.objects.filter(status=Booking.STATUS_CHECKEDIN).count()},
        {'label': 'طلبات المطعم', 'value': Order.objects.count()},
        {'label': 'الخدمات المجدولة', 'value': ServiceRequest.objects.filter(status=ServiceRequest.STATUS_SCHEDULED).count()},
        {'label': 'الحوادث المفتوحة', 'value': 0},
        {'label': 'المفاتيح النشطة', 'value': Booking.objects.filter(status=Booking.STATUS_CHECKEDIN).count()},
    ]
    return JsonResponse({'kpis': kpis})


@api_auth
@require_GET
def audit_recent(request):
    events = [
        {'action': e.action, 'detail': e.detail, 'at': e.at.strftime('%Y-%m-%d %H:%M')}
        for e in AuditEvent.objects.all()[:12]
    ]
    return JsonResponse({'events': events})


@api_auth
@require_GET
def rooms_available(request):
    arrive = request.GET.get('arrive')
    depart = request.GET.get('depart')
    rooms = Room.objects.filter(status=Room.STATUS_AVAILABLE)
    if arrive and depart:
        busy = Booking.objects.filter(
            arrive__lt=depart,
            depart__gt=arrive,
            status__in=[Booking.STATUS_CONFIRMED, Booking.STATUS_CHECKEDIN],
        ).values_list('room_id', flat=True)
        rooms = rooms.exclude(pk__in=busy)
    return JsonResponse([
        {
            'id': room.pk,
            'number': room.number,
            'label': room.label,
            'rate': str(room.rate),
            'capacity': room.capacity,
            'room_type': room.room_type,
        }
        for room in rooms
    ], safe=False)


@api_auth
@require_http_methods(['GET', 'POST'])
@transaction.atomic
def bookings(request):
    if request.method == 'GET':
        qs = Booking.objects.select_related('room').all()
        status = request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return JsonResponse([booking_json(b) for b in qs], safe=False)

    payload = request.POST if request.POST else json.loads(request.body or '{}')
    room_id = payload.get('room')
    room = Room.objects.filter(pk=room_id).first() if str(room_id).isdigit() else None
    if room is None:
        return JsonResponse({'error': 'اختر غرفة صالحة'}, status=400)

    try:
        arrive = datetime.strptime(payload.get('arrive', ''), '%Y-%m-%d').date()
        depart = datetime.strptime(payload.get('depart', ''), '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'error': 'تواريخ الوصول والمغادرة غير صالحة'}, status=400)

    guests = int(payload.get('guests') or 1)
    coupon = (payload.get('coupon') or '').strip().upper()
    discount_rate = COUPONS.get(coupon, Decimal('0'))
    rate = Decimal(str(room.rate)) * max((depart - arrive).days, 1)
    discount = (rate * discount_rate).quantize(Decimal('0.01'))

    next_pk = (Booking.objects.order_by('-pk').values_list('pk', flat=True).first() or 0) + 1
    booking = Booking(
        code=f'BKG-{1000 + next_pk}',
        guest_name=(payload.get('guest') or '').strip(),
        room=room,
        arrive=arrive,
        depart=depart,
        guests=guests,
        channel=payload.get('channel') or 'الاستقبال',
        coupon=coupon,
        discount=discount,
    )
    try:
        booking.save()
    except Exception as exc:
        return JsonResponse({'error': str(exc)}, status=400)

    _audit(request, 'CREATE_BOOKING', booking.code)
    return JsonResponse(booking_json(booking), status=201)


@api_auth
@require_GET
def booking_detail(request, pk):
    booking = get_object_or_404(Booking.objects.select_related('room'), pk=pk)
    data = booking_json(booking)
    data['payments'] = [
        {'id': p.pk, 'amount': str(p.amount), 'method': p.method, 'at': p.created_at.isoformat()}
        for p in booking.payments.all()
    ]
    data['orders'] = [
        {'id': o.pk, 'items': o.items, 'total': str(o.total), 'at': o.created_at.isoformat()}
        for o in booking.orders.all()
    ]
    data['services'] = [
        {'id': s.pk, 'option': s.option, 'charge': str(s.charge), 'at': s.scheduled_at.isoformat()}
        for s in booking.services.all()
    ]
    return JsonResponse(data)


@api_auth
@require_http_methods(['PATCH'])
@transaction.atomic
def booking_checkin(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if booking.status != Booking.STATUS_CONFIRMED:
        return JsonResponse({'error': 'لا يمكن تسجيل الوصول لهذا الحجز'}, status=409)
    booking.status = Booking.STATUS_CHECKEDIN
    booking.checked_in_at = timezone.now()
    booking.save(update_fields=['status', 'checked_in_at'])
    booking.room.status = Room.STATUS_OCCUPIED
    booking.room.save(update_fields=['status'])
    _audit(request, 'CHECK_IN', booking.code)
    return JsonResponse(booking_json(booking))


@api_auth
@require_http_methods(['PATCH'])
@transaction.atomic
def booking_checkout(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if booking.status != Booking.STATUS_CHECKEDIN:
        return JsonResponse({'error': 'الحجز ليس في حالة إقامة'}, status=409)
    if booking.balance > 0:
        return JsonResponse(
            {'error': f'لا يمكن المغادرة قبل تسوية الرصيد المتبقي: {booking.balance} ريال'},
            status=409,
        )
    booking.status = Booking.STATUS_CHECKEDOUT
    booking.checked_out_at = timezone.now()
    booking.save(update_fields=['status', 'checked_out_at'])
    booking.room.status = Room.STATUS_AVAILABLE
    booking.room.save(update_fields=['status'])
    _audit(request, 'CHECK_OUT', booking.code)
    return JsonResponse(booking_json(booking))


@api_auth
@require_http_methods(['GET', 'POST'])
@transaction.atomic
def payments(request):
    if request.method == 'GET':
        return JsonResponse([
            {
                'id': p.pk,
                'booking': p.booking.code,
                'amount': str(p.amount),
                'method': p.method,
                'at': p.created_at.strftime('%Y-%m-%d %H:%M'),
            }
            for p in Payment.objects.select_related('booking').all()[:50]
        ], safe=False)

    payload = request.POST if request.POST else json.loads(request.body or '{}')
    booking = _find_booking(payload.get('booking'))
    if booking is None:
        return JsonResponse({'error': 'اختر حجزاً صالحاً'}, status=400)
    amount = _decimal(payload.get('amount'))
    if amount is None or amount <= 0:
        return JsonResponse({'error': 'مبلغ الدفع غير صالح'}, status=400)
    if amount > booking.balance:
        return JsonResponse({'error': 'المبلغ يتجاوز الرصيد المتبقي'}, status=400)
    payment = Payment.objects.create(
        booking=booking,
        amount=amount,
        method=payload.get('method') or 'نقدي',
    )
    _audit(request, 'PAYMENT', f'{booking.code}: {amount}')
    return JsonResponse({'id': payment.pk, 'booking': booking.code, 'amount': str(amount)}, status=201)


@api_auth
@require_GET
def invoice(request, pk):
    booking = get_object_or_404(Booking.objects.select_related('room'), pk=pk) if str(pk).isdigit() else get_object_or_404(Booking, code=pk)
    return JsonResponse({
        'booking': booking_json(booking),
        'payments': [
            {'id': p.pk, 'amount': str(p.amount), 'method': p.method, 'at': p.created_at.isoformat()}
            for p in booking.payments.all()
        ],
    })


@api_auth
@require_GET
def menu(request):
    return JsonResponse([
        {'id': item.pk, 'name': item.name, 'category': item.category, 'price': str(item.price)}
        for item in MenuItem.objects.filter(available=True)
    ], safe=False)


@api_auth
@require_http_methods(['GET', 'POST'])
@transaction.atomic
def orders(request):
    if request.method == 'GET':
        return JsonResponse([
            {
                'id': order.pk,
                'booking': order.booking.code,
                'items': order.items,
                'total': str(order.total),
                'at': order.created_at.strftime('%Y-%m-%d %H:%M'),
            }
            for order in Order.objects.select_related('booking').all()[:50]
        ], safe=False)

    payload = request.POST if request.POST else json.loads(request.body or '{}')
    booking = _find_booking(payload.get('booking'))
    if booking is None or booking.status != Booking.STATUS_CHECKEDIN:
        return JsonResponse({'error': 'اختر إقامة نشطة أولاً'}, status=400)
    raw_items = payload.get('items')
    if isinstance(raw_items, str):
        try:
            raw_items = json.loads(raw_items)
        except ValueError:
            try:
                raw_items = ast.literal_eval(raw_items)
            except (ValueError, SyntaxError):
                raw_items = [x.strip() for x in raw_items.split(',') if x.strip()]
    if isinstance(raw_items, dict):
        raw_items = [raw_items]
    if not isinstance(raw_items, list) or not raw_items:
        return JsonResponse({'error': 'أضف أصنافاً إلى السلة'}, status=400)

    names, total = [], Decimal('0')
    for entry in raw_items:
        item_id = entry.get('id') if isinstance(entry, dict) else entry
        menu_item = MenuItem.objects.filter(pk=item_id).first() if str(item_id).isdigit() else None
        if menu_item is None:
            return JsonResponse({'error': 'صنف غير معروف في القائمة'}, status=400)
        names.append(menu_item.name)
        total += menu_item.price

    order = Order.objects.create(booking=booking, items='، '.join(names), total=total)
    _audit(request, 'POS_ORDER', f'{booking.code}: {order.items}')
    return JsonResponse({'id': order.pk, 'items': order.items, 'total': str(total)}, status=201)


@api_auth
@require_GET
def inventory(request):
    return JsonResponse([
        {
            'id': item.pk,
            'name': item.name,
            'price': '0.00',
            'stock': item.quantity,
            'unit': item.unit,
            'min_level': item.min_level,
        }
        for item in InventoryItem.objects.all()
    ], safe=False)


@api_auth
@require_http_methods(['PATCH'])
@transaction.atomic
def restock(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    item.quantity += 10
    item.save(update_fields=['quantity'])
    _audit(request, 'RESTOCK', item.name)
    return JsonResponse({'id': item.pk, 'stock': item.quantity})


@api_auth
@require_GET
def service_options(request, kind):
    config = ServiceRequest.TYPES.get(kind)
    if config is None:
        return JsonResponse({'error': 'نوع خدمة غير معروف'}, status=404)
    return JsonResponse([
        {'id': index + 1, 'name': label, 'price': str(price)}
        for index, (label, price) in enumerate(config['options'])
    ], safe=False)


@api_auth
@require_http_methods(['GET', 'POST'])
@transaction.atomic
def services(request):
    if request.method == 'GET':
        return JsonResponse([
            {
                'id': s.pk,
                'booking': s.booking.code,
                'option': s.option,
                'charge': str(s.charge),
                'when': s.scheduled_at.strftime('%Y-%m-%d %H:%M'),
                'status': s.get_status_display(),
            }
            for s in ServiceRequest.objects.select_related('booking').all()[:50]
        ], safe=False)

    payload = request.POST if request.POST else json.loads(request.body or '{}')
    kind = payload.get('type') or payload.get('kind') or ''
    config = ServiceRequest.TYPES.get(kind)
    if config is None:
        return JsonResponse({'error': 'نوع خدمة غير معروف'}, status=400)
    booking = _find_booking(payload.get('booking'))
    if booking is None or booking.status != Booking.STATUS_CHECKEDIN:
        return JsonResponse({'error': 'اختر إقامة نشطة أولاً'}, status=400)
    option_id = str(payload.get('serviceType') or payload.get('option') or '')
    options = config['options']
    if option_id.isdigit() and 1 <= int(option_id) <= len(options):
        option_name, charge = options[int(option_id) - 1]
    else:
        match = next((o for o in options if o[0] == option_id), None)
        if match is None:
            return JsonResponse({'error': 'اختر خدمة صالحة'}, status=400)
        option_name, charge = match

    when_raw = payload.get('when') or ''
    try:
        scheduled_at = datetime.strptime(when_raw[:16], '%Y-%m-%dT%H:%M')
    except ValueError:
        scheduled_at = timezone.now().replace(tzinfo=None)
    service = ServiceRequest.objects.create(
        booking=booking,
        kind=kind,
        option=option_name,
        scheduled_at=scheduled_at,
        charge=charge,
    )
    _audit(request, 'SERVICE', f'{booking.code}: {option_name}')
    return JsonResponse({'id': service.pk, 'option': option_name, 'charge': str(charge)}, status=201)


def _report_rows(kind, date_from='', date_to=''):
    qs = Booking.objects.select_related('room').all()
    if date_from:
        qs = qs.filter(created_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__date__lte=date_to)

    if kind == 'payments':
        rows = [
            {'المرجع': p.pk, 'الحجز': p.booking.code, 'المبلغ': str(p.amount), 'الطريقة': p.method, 'التاريخ': p.created_at.strftime('%Y-%m-%d')}
            for p in Payment.objects.select_related('booking').all()
        ]
    elif kind == 'orders':
        rows = [
            {'المرجع': o.pk, 'الحجز': o.booking.code, 'الأصناف': o.items, 'المبلغ': str(o.total), 'التاريخ': o.created_at.strftime('%Y-%m-%d')}
            for o in Order.objects.select_related('booking').all()
        ]
    elif kind == 'services':
        rows = [
            {'المرجع': s.pk, 'الحجز': s.booking.code, 'الخدمة': s.option, 'المبلغ': str(s.charge), 'التاريخ': s.scheduled_at.strftime('%Y-%m-%d')}
            for s in ServiceRequest.objects.select_related('booking').all()
        ]
    else:
        rows = [
            {'الحجز': b.code, 'النزيل': b.guest_name, 'الغرفة': b.room.label, 'الوصول': b.arrive.isoformat(), 'المغادرة': b.depart.isoformat(), 'الحالة': b.get_status_display(), 'الرصيد': str(b.balance)}
            for b in qs
        ]
    return rows


@api_auth
@require_GET
def reports(request, kind):
    rows = _report_rows(kind, request.GET.get('from', ''), request.GET.get('to', ''))
    return JsonResponse({'kind': kind, 'rows': rows, 'count': len(rows)})


@api_auth
@require_GET
def reports_csv(request, kind):
    rows = _report_rows(kind, request.GET.get('from', ''), request.GET.get('to', ''))
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="hotel-{kind}.csv"'
    response.write('\ufeff')
    writer = csv.DictWriter(response, fieldnames=list(rows[0].keys()) if rows else ['No data'])
    writer.writeheader()
    writer.writerows(rows)
    return response


@api_auth
@require_GET
def staff(request):
    return JsonResponse([
        {
            'id': user.pk,
            'username': user.username,
            'name': user.get_full_name() or user.username,
            'email': user.email,
            'role': 'Admin' if user.is_superuser else 'Staff',
            'status': 'Active' if user.is_active else 'Inactive',
        }
        for user in User.objects.order_by('username')
    ], safe=False)
