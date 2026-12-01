from django.utils import timezone
from .models import VisitorLog


class VisitorTrackingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Track public shop pages only (ignore static, media, dashboard)
        path = request.path
        if not (path.startswith('/static/') or path.startswith('/media/') or path.startswith('/dashboard/') or path.startswith('/django-admin/')):
            if not request.session.session_key:
                request.session.create()
            session_key = request.session.session_key or 'anon'
            today = timezone.now().date()

            # Log unique visit per session per day on that path
            if not VisitorLog.objects.filter(session_key=session_key, visit_date=today, path=path).exists():
                x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
                ip = x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')
                VisitorLog.objects.create(
                    ip_address=ip,
                    session_key=session_key,
                    path=path[:255],
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:300],
                    visit_date=today,
                )
        return response
