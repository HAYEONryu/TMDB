"""Latest explicit result change per employee/customer/Korean day; no state inference."""
import re
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from django.db import connection, transaction
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET
from apps.accounts.access import AccessError, actor_identity, require_role
from apps.accounts.models import User
from apps.common.http import api_errors, identifier
from apps.consultations.queries import audit_started_at, staff_consultation_saves
from apps.customers.cohorts import KST
from apps.customers.employee import optional_queue_identity
from apps.customers.models import Customer
from apps.sites.models import GlobalSettings, Site

RESULTS = [('NO_ANSWER','부재'),('DELETE_REQUEST','삭제요망'),('REJECTED','거절'),
           ('NEXT_SITE','다음현장 연락'),('INTERESTED','가망고객')]


def result_counts_by_date(actor, site_id, start, end, now):
    """Count each customer's final result change per Korean day for this employee."""
    latest = staff_consultation_saves().filter(
        actor=actor, customer__site_id=site_id,
        changed_fields__contains=['call_result'], saved_at__gte=start, saved_at__lt=end, saved_at__lte=now,
    ).annotate(day=TruncDate('saved_at', tzinfo=KST)).order_by(
        'day', 'customer_id', '-saved_at', '-customer_version', '-pk',
    ).distinct('day', 'customer_id').values_list('day', 'after_values')
    counts = defaultdict(Counter)
    for day, snapshot in latest.iterator(chunk_size=2000):
        result = snapshot.get('call_result') if isinstance(snapshot, dict) else None
        if not isinstance(snapshot, dict) or 'call_result' not in snapshot or (
            result not in (None, '') and result not in Customer.CallResult.values
        ):
            counts[day] = None
        elif result and counts[day] is not None:
            counts[day][result] += 1
    return counts


def result_summary(day, counts, beginning):
    """Use the same coverage and units for the daily breakdown and performance."""
    if counts is None or beginning is None or day < beginning.date():
        return {'status': 'unavailable', 'attempts': None, 'connected': None}
    attempts = counts.total()
    return {
        'status': 'partial' if day == beginning.date() and beginning.time() != time.min else 'available',
        'attempts': attempts,
        'connected': attempts - counts[Customer.CallResult.NO_ANSWER],
    }


def daily_results(actor, site_id, day, now):
    start = datetime.combine(day, time.min, KST)
    audit_start = audit_started_at()
    beginning = audit_start.astimezone(KST) if audit_start else None
    counts = Counter()
    if beginning and day >= beginning.date():
        counts = result_counts_by_date(actor, site_id, start, start + timedelta(days=1), now).get(day, counts)
    summary = result_summary(day, counts, beginning)
    total = summary['attempts']
    items = [{'code': code, 'label': label, 'count': None if total is None else counts[code]} for code, label in RESULTS]
    return {
        'date': day.isoformat(), 'status': summary['status'], 'total': total,
        'other_count': None if total is None else total - sum(item['count'] for item in items),
        'coverage_from': audit_start.isoformat() if audit_start else None,
        'earliest_date': beginning.date().isoformat() if beginning else None,
        'items': items,
    }


@require_GET
@require_role(User.Role.EMPLOYEE)
@api_errors
def daily(request):
    optional_queue_identity(request);actor_identity(request)
    if set(request.GET)-{'site_id','date'} or any(len(request.GET.getlist(k))!=1 for k in request.GET):
        raise AccessError('VALIDATION_ERROR','현장과 조회 날짜만 선택해 주세요.',422)
    with transaction.atomic():
        with connection.cursor() as cursor:cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        now=timezone.now();today=now.astimezone(KST).date();value=request.GET.get('date',today.isoformat())
        try:
            if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',value):raise ValueError()
            day=date.fromisoformat(value)
        except ValueError:raise AccessError('VALIDATION_ERROR','조회 날짜는 YYYY-MM-DD 형식으로 선택해 주세요.',422)
        if day>today:raise AccessError('VALIDATION_ERROR','오늘 또는 이전 날짜를 선택해 주세요.',422)
        selected=request.GET.get('site_id')
        site_id=identifier(selected) if selected else GlobalSettings.objects.filter(pk=1).values_list('default_site_id',flat=True).first()
        if site_id and not Site.objects.filter(pk=site_id).exists():raise AccessError('SITE_DELETED','현장이 삭제되었거나 존재하지 않습니다.',409)
        data=daily_results(request.user,site_id,day,now)
        data.update(site_id=str(site_id) if site_id else None,business_date=today.isoformat(),as_of=now.isoformat())
    return JsonResponse(data)
