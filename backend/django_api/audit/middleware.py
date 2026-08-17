import time

from .models import AuditLog

SKIP_PREFIXES = ("/static/", "/media/", "/admin/jsi18n/")


class AuditLogMiddleware:
    """Records every API request for compliance/traceability (who did what, when)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()
        response = self.get_response(request)
        duration_ms = (time.monotonic() - start) * 1000

        if request.path.startswith(SKIP_PREFIXES):
            return response

        try:
            user = request.user if request.user.is_authenticated else None
        except Exception:
            user = None

        try:
            AuditLog.objects.create(
                user=user,
                method=request.method,
                path=request.path[:500],
                status_code=response.status_code,
                ip_address=self._get_client_ip(request),
                duration_ms=duration_ms,
            )
        except Exception:
            # Never let audit logging break the request/response cycle.
            pass

        return response

    @staticmethod
    def _get_client_ip(request):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")
