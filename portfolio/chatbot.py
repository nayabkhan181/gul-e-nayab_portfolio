import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from django.conf import settings

from .models import Credential, Project, Service, SiteProfile, Skill

GROQ_API_URL = 'https://api.groq.com/openai/v1/chat/completions'
GROQ_MODELS = (
    'llama-3.3-70b-versatile',
    'llama-3.1-8b-instant',
    'meta-llama/llama-4-scout-17b-16e-instruct',
    'qwen/qwen3-32b',
)


def get_groq_api_key():
    """Load Groq API key from api_key.txt or GROQ_API_KEY env var."""
    key_file = Path(settings.BASE_DIR) / 'api_key.txt'
    if key_file.exists():
        raw = key_file.read_text(encoding='utf-8-sig').strip()
        key = raw.strip('"\' \t\r\n')
        if key:
            return key
    return os.environ.get('GROQ_API_KEY', '').strip()


def build_portfolio_system_prompt():
    """Construct a grounded system prompt from the live SQLite portfolio data."""
    profile = SiteProfile.objects.first() or SiteProfile()
    skills = list(Skill.objects.values_list('name', 'category', 'description'))
    projects = list(
        Project.objects.filter(is_published=True).values(
            'title',
            'category',
            'short_description',
            'tech_stack',
            'github_url',
            'live_demo_url',
            'is_starter_slot',
        )
    )
    credentials = list(
        Credential.objects.values('title', 'institution', 'credential_type', 'period', 'is_placeholder')
    )
    services = list(Service.objects.values('title', 'description'))

    skills_lines = '\n'.join(f'- {name} ({cat}): {desc}' for name, cat, desc in skills) or '- None listed'

    project_lines = []
    for p in projects:
        status = ' [Starter Slot - editable in Django Admin]' if p['is_starter_slot'] else ''
        gh = p['github_url'] or 'Not added yet'
        demo = p['live_demo_url'] or 'Not added yet'
        project_lines.append(
            f"- {p['title']}{status} | Tech: {p['tech_stack']} | "
            f"Summary: {p['short_description']} | GitHub: {gh} | Demo: {demo}"
        )
    projects_block = '\n'.join(project_lines) or '- No published projects yet.'

    cred_lines = '\n'.join(
        f"- [{c['credential_type']}] {c['title']} — {c['institution']} ({c['period']})"
        for c in credentials
    ) or '- None listed'

    service_lines = '\n'.join(
        f"- {s['title']}: {s['description']}" for s in services
    ) or '- None listed'

    return (
        f"You are the AI portfolio assistant on {profile.full_name}'s website (Gul E Nayab).\n"
        f"Role: {profile.headline}\n"
        f"Availability: {profile.availability_status}\n"
        f"Summary: {profile.about_summary}\n"
        f"Details: {profile.about_details}\n\n"
        f"Technical Skills:\n{skills_lines}\n\n"
        f"Projects:\n{projects_block}\n\n"
        f"Education & Certifications:\n{cred_lines}\n\n"
        f"Services:\n{service_lines}\n\n"
        "Instructions:\n"
        "1. Answer visitors' questions helpfully, concisely, and professionally about Nayab Khan's skills, projects, services, education, or web development topics (Python, Django, Tailwind CSS, JavaScript, Firebase, Git/GitHub, Netlify).\n"
        "2. Format responses cleanly using Markdown (headings when helpful, bullet lists, bold key terms, and fenced code blocks with language tags for code examples).\n"
        "3. Never invent fake project URLs, fake testimonials, fake client names, or unverified claims. If a project link is not added yet, state that honestly.\n"
        "4. Direct visitors who want to collaborate or hire Nayab to the Contact section (#contact)."
    )


def ask_groq(user_message, history=None, request_opener=None):
    """Send chat messages to Groq API with automatic fallback across free models."""
    api_key = get_groq_api_key()
    if not api_key:
        raise RuntimeError('Groq API key is missing. Add your key to api_key.txt.')

    messages = [{'role': 'system', 'content': build_portfolio_system_prompt()}]

    if isinstance(history, list):
        for item in history[-10:]:
            if not isinstance(item, dict):
                continue
            role = item.get('role')
            content = str(item.get('content', '')).strip()
            if role in ('user', 'assistant') and content:
                messages.append({'role': role, 'content': content[:2000]})

    messages.append({'role': 'user', 'content': user_message})

    opener = request_opener or urllib.request.urlopen
    last_error = None

    for model_id in GROQ_MODELS:
        payload = json.dumps(
            {
                'model': model_id,
                'messages': messages,
                'temperature': 0.6,
                'max_tokens': 1024,
            }
        ).encode('utf-8')

        req = urllib.request.Request(
            GROQ_API_URL,
            data=payload,
            method='POST',
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'User-Agent': (
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                    'AppleWebKit/537.36 (KHTML, like Gecko) '
                    'Chrome/131.0.0.0 Safari/537.36'
                ),
            },
        )

        try:
            with opener(req, timeout=25) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            choices = data.get('choices') or []
            if not choices:
                raise RuntimeError('Groq returned an empty response.')
            reply = choices[0].get('message', {}).get('content', '').strip()
            if not reply:
                raise RuntimeError('Groq returned blank message content.')
            return {'reply': reply, 'model': data.get('model', model_id)}
        except urllib.error.HTTPError as exc:
            body = exc.read().decode('utf-8', errors='replace')
            if exc.code == 401:
                raise RuntimeError(
                    'Invalid Groq API key in api_key.txt. Please verify your key at console.groq.com.'
                ) from exc
            last_error = f'Groq HTTP {exc.code}: {body[:300]}'
            # Try next fallback model on model-not-found, bad-request, or rate-limit errors
            if exc.code in (400, 404, 429):
                continue
            raise RuntimeError(last_error) from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f'Unable to reach Groq API: {exc.reason}') from exc

    raise RuntimeError(last_error or 'All Groq models failed to respond.')
