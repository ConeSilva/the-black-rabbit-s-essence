from django.conf import settings
from django.utils import timezone
from django.shortcuts import redirect

class AutoLogoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated:
            return self.get_response(request)

        last_touch = request.session.get('last_touch')
        now_ts = int(timezone.now().timestamp())
        max_age = getattr(settings, 'SESSION_COOKIE_AGE', 1800)

        if last_touch and (now_ts - int(last_touch) > max_age):
            from django.contrib.auth import logout
            logout(request)
            return redirect('home')

        request.session['last_touch'] = now_ts
        return self.get_response(request)