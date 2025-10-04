from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from datetime import datetime, timezone
import pytz

class CurrentWeekMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Add current week information to request state
        utc_now = datetime.now(timezone.utc)

        # Get current week start (Sunday)
        days_since_sunday = utc_now.weekday() + 1
        if utc_now.weekday() == 6:  # Sunday
            days_since_sunday = 0

        week_start = utc_now.replace(hour=0, minute=0, second=0, microsecond=0) - timezone.timedelta(days=days_since_sunday)
        week_end = week_start + timezone.timedelta(days=6, hours=23, minutes=59, seconds=59)

        request.state.current_week_start = week_start
        request.state.current_week_end = week_end
        request.state.utc_now = utc_now

        response = await call_next(request)
        return response