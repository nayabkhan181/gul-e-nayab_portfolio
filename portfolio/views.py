import json

from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .chatbot import ask_groq
from .forms import ContactForm, OwnerAuthenticationForm
from .models import Credential, Project, Service, SiteProfile, Skill


def _get_site_profile():
    """Return the configured SiteProfile or an unsaved fallback instance."""
    profile = SiteProfile.objects.first()
    if profile is None:
        profile = SiteProfile()
    return profile


def _build_home_context(contact_form=None):
    """Build template context shared by the home page."""
    skills = Skill.objects.all()
    projects = Project.objects.filter(is_published=True)
    credentials = Credential.objects.all()
    services = Service.objects.all()

    return {
        'profile': _get_site_profile(),
        'skills': skills,
        'backend_skills': skills.filter(category=Skill.CATEGORY_BACKEND),
        'frontend_skills': skills.filter(category=Skill.CATEGORY_FRONTEND),
        'cloud_skills': skills.filter(category=Skill.CATEGORY_CLOUD_TOOLS),
        'projects': projects,
        'project_categories': Project.CATEGORY_CHOICES,
        'educations': credentials.filter(credential_type=Credential.TYPE_EDUCATION),
        'certifications': credentials.filter(
            credential_type=Credential.TYPE_CERTIFICATION
        ),
        'services': services,
        'contact_form': contact_form or ContactForm(),
    }


class OwnerLoginView(auth_views.LoginView):
    """Secure owner login view protecting the private Django Admin dashboard."""

    template_name = 'portfolio/login.html'
    authentication_form = OwnerAuthenticationForm

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_active and request.user.is_staff and request.user.is_superuser:
                return redirect('/admin/')
            next_url = request.GET.get('next') or request.POST.get('next') or ''
            if next_url.startswith('/admin'):
                return render(
                    request,
                    'portfolio/access_denied.html',
                    {'profile': _get_site_profile()},
                    status=403,
                )
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = _get_site_profile()
        return context


def home(request):
    """Render the single-page portfolio with all 7 sections."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Thank you! Your message has been sent and saved. Nayab will get back to you soon.',
            )
            return redirect(f"{reverse('portfolio:home')}#contact")
        messages.error(
            request,
            'Please check the highlighted fields below and try submitting again.',
        )
        return render(request, 'portfolio/home.html', _build_home_context(form))

    return render(request, 'portfolio/home.html', _build_home_context())


@require_POST
def contact_submit(request):
    """Handle progressive-enhancement AJAX contact submissions cleanly."""
    form = ContactForm(request.POST)
    if form.is_valid():
        form.save()
        return JsonResponse(
            {
                'success': True,
                'message': 'Thank you! Your message has been received and saved.',
            }
        )

    return JsonResponse(
        {
            'success': False,
            'message': 'Please fix the validation errors below.',
            'errors': form.errors,
        },
        status=400,
    )


def project_detail(request, slug):
    """Render a dedicated detail page for an individual published project."""
    project = get_object_or_404(Project, slug=slug, is_published=True)
    other_projects = (
        Project.objects.filter(is_published=True).exclude(pk=project.pk)[:3]
    )
    return render(
        request,
        'portfolio/project_detail.html',
        {
            'profile': _get_site_profile(),
            'project': project,
            'other_projects': other_projects,
        },
    )


@require_POST
def chatbot_reply(request):
    """Receive a chat message and respond via Groq LLM."""
    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse(
            {'success': False, 'error': 'Invalid JSON request payload.'},
            status=400,
        )

    user_message = str(payload.get('message', '')).strip()
    if not user_message:
        return JsonResponse(
            {'success': False, 'error': 'Please enter a message before sending.'},
            status=400,
        )
    if len(user_message) > 2000:
        return JsonResponse(
            {'success': False, 'error': 'Message is too long (max 2000 characters).'},
            status=400,
        )

    history = payload.get('history', [])

    try:
        result = ask_groq(user_message, history=history)
        return JsonResponse(
            {
                'success': True,
                'reply': result['reply'],
                'model': result['model'],
            }
        )
    except RuntimeError as exc:
        return JsonResponse(
            {'success': False, 'error': str(exc)},
            status=502,
        )
    except Exception as exc:
        return JsonResponse(
            {'success': False, 'error': f'Unexpected chat error: {exc}'},
            status=500,
        )
