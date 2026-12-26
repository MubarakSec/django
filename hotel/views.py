"""Serve the Sentinel Grand Hotel frontend through Django and expose its API."""

import mimetypes
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie

LEAVE_LINK = (
    '<a class="nav-link new-module" data-nav="leave-management" '
    'href="/hotel/leave/manage_department/">'
    '<span class="ico">🗓️</span>إدارة الإجازات والموظفين</a>'
)
HR_GROUP_END = '<div class="nav-group">الأجهزة الذكية</div>'


@ensure_csrf_cookie
def hotel_page(request, page="index.html"):
    """Serve any file from the hotel bundle, injecting CSRF and the HR link into HTML."""
    root = Path(settings.HOTEL_DIR).resolve()
    relative = Path(page or "index.html")
    target = (root / relative).resolve()

    # Never allow path traversal outside the hotel bundle.
    if not target.is_relative_to(root) or not target.is_file():
        raise Http404("Hotel page not found")

    if target.suffix.lower() != ".html":
        content_type = mimetypes.guess_type(target)[0] or "application/octet-stream"
        return FileResponse(target.open("rb"), content_type=content_type)

    html = target.read_text(encoding="utf-8-sig")
    csrf_token = get_token(request)
    html = html.replace(
        "</head>",
        f'<meta name="csrf-token" content="{csrf_token}" />\n  </head>',
        1,
    )
    if HR_GROUP_END in html and 'data-nav="leave-management"' not in html:
        html = html.replace(HR_GROUP_END, LEAVE_LINK + "\n        " + HR_GROUP_END, 1)

    if 'data-op="' in html and 'assets/backend.js' not in html:
        html = html.replace(
            "</body>",
            '<script src="/hotel/assets/backend.js"></script>\n  </body>',
            1,
        )

    return HttpResponse(html, content_type="text/html; charset=utf-8")
