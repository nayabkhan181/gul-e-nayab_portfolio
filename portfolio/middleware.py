from django.shortcuts import redirect, render
from django.urls import reverse

from .models import SiteProfile


class AdminAccessMiddleware:
    """Enforce backend authentication and admin permissions for all /admin/ routes."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/admin'):
            user = getattr(request, 'user', None)
            if user is None or not user.is_authenticated:
                login_url = reverse('portfolio:login')
                next_target = (
                    '/admin/'
                    if request.path.startswith('/admin/login')
                    else request.get_full_path()
                )
                return redirect(f'{login_url}?next={next_target}')

            if not (user.is_active and user.is_staff and user.is_superuser):
                profile = SiteProfile.objects.first() or SiteProfile()
                return render(
                    request,
                    'portfolio/access_denied.html',
                    {'profile': profile},
                    status=403,
                )

        return self.get_response(request)
