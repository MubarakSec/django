from .models import Leave


def pending_leaves(request):
    """Expose pending leave notifications to every template (used by nav.html)."""
    if not request.user.is_authenticated:
        return {}

    pending = Leave.objects.filter(status=Leave.STATUS_PENDING).select_related(
        "employee", "leave_type"
    )
    return {
        "pending_leave_count": pending.count(),
        "recent_pending_leaves": pending[:5],
    }
