import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils.html import escape

from .chatbot import get_groq_api_key
from .models import ContactMessage, Credential, Project, Service, SiteProfile, Skill


class PortfolioTests(TestCase):
    """Tests covering models, seeding, views, project detail, and contact form."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_portfolio')

    def test_seed_creates_expected_initial_content(self):
        self.assertEqual(SiteProfile.objects.first().full_name, 'Nayab Khan')
        self.assertEqual(Skill.objects.count(), 9)
        self.assertEqual(Project.objects.count(), 3)
        self.assertEqual(Credential.objects.count(), 3)
        self.assertEqual(Service.objects.count(), 4)

    def test_home_page_renders_all_sections_and_skills(self):
        response = self.client.get(reverse('portfolio:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Gul E Nayab')
        self.assertNotContains(response, 'nayab_khan')
        self.assertContains(response, 'AI Django Full Stack Web Developer')
        self.assertContains(response, 'nk-personal-logo')
        self.assertContains(response, 'images/nk-logo.png')
        self.assertNotContains(response, '>NK<')
        self.assertContains(response, 'DeveloperProfile')
        self.assertNotContains(response, 'Admin Dashboard')
        self.assertNotContains(response, '/admin/')
        self.assertContains(response, 'id="nkPreloader"')
        self.assertContains(response, 'id="nkComingSoonModal"')
        self.assertContains(response, 'LOADING PORTFOLIO...')
        self.assertContains(response, 'id="nkPreloaderBar"')
        self.assertContains(response, '#cv')
        self.assertContains(response, 'cdn.tailwindcss.com')
        self.assertNotContains(response, 'bootstrap.min.css')

        for section_id in (
            'id="home"',
            'id="about"',
            'id="skills"',
            'id="projects"',
            'id="education"',
            'id="services"',
            'id="cv"',
            'id="contact"',
        ):
            self.assertContains(response, section_id)

        for skill_name in (
            'Python',
            'Django',
            'HTML',
            'CSS',
            'JavaScript',
            'Bootstrap',
            'Firebase',
            'Git &amp; GitHub',
            'Netlify',
        ):
            self.assertContains(response, skill_name)

    def test_project_detail_view_and_slug_generation(self):
        real_project = Project.objects.create(
            title='Real Django Storefront',
            category=Project.CATEGORY_FULLSTACK,
            short_description='An authentic e-commerce app built with Django.',
            tech_stack='Python, Django, Bootstrap, SQLite',
            github_url='https://github.com/example/storefront',
            live_demo_url='https://example.com/demo',
            is_starter_slot=False,
        )
        self.assertEqual(real_project.slug, 'real-django-storefront')

        response = self.client.get(
            reverse('portfolio:project_detail', args=[real_project.slug])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Real Django Storefront')
        self.assertContains(response, 'https://github.com/example/storefront')
        self.assertContains(response, 'https://example.com/demo')

    def test_unpublished_project_returns_404(self):
        hidden = Project.objects.create(
            title='Draft Hidden Project',
            short_description='Not yet public.',
            tech_stack='Python, Django',
            is_published=False,
        )
        response = self.client.get(
            reverse('portfolio:project_detail', args=[hidden.slug])
        )
        self.assertEqual(response.status_code, 404)

    def test_contact_form_standard_post_saves_message(self):
        response = self.client.post(
            reverse('portfolio:home'),
            data={
                'name': 'Alex Rivera',
                'email': 'alex@example.com',
                'subject': 'Django Project Inquiry',
                'message': 'Hello Nayab, I would like to discuss a Django web application.',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)
        saved = ContactMessage.objects.first()
        self.assertEqual(saved.name, 'Alex Rivera')
        self.assertFalse(saved.is_read)

    def test_contact_form_ajax_validation_and_success(self):
        bad_response = self.client.post(
            reverse('portfolio:contact_submit'),
            data={
                'name': 'A',
                'email': 'not-an-email',
                'subject': '',
                'message': 'short',
            },
        )
        self.assertEqual(bad_response.status_code, 400)
        self.assertFalse(bad_response.json()['success'])
        self.assertEqual(ContactMessage.objects.count(), 0)

        good_response = self.client.post(
            reverse('portfolio:contact_submit'),
            data={
                'name': 'Samira Patel',
                'email': 'samira@example.com',
                'subject': 'Portfolio Feedback',
                'message': 'Clean architecture and responsive design!',
            },
        )
        self.assertEqual(good_response.status_code, 200)
        self.assertTrue(good_response.json()['success'])
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_chatbot_widget_rendered_and_api_key_never_exposed(self):
        response = self.client.get(reverse('portfolio:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="nkChatbotRoot"')
        self.assertContains(response, 'id="nkChatToggle"')
        self.assertContains(response, 'marked.min.js')
        self.assertContains(response, 'dompurify')
        api_key = get_groq_api_key()
        if api_key:
            self.assertNotContains(response, api_key)

    def test_chatbot_endpoint_validation_and_mocked_reply(self):
        empty_resp = self.client.post(
            reverse('portfolio:chatbot_reply'),
            data=json.dumps({'message': '   '}),
            content_type='application/json',
        )
        self.assertEqual(empty_resp.status_code, 400)
        self.assertFalse(empty_resp.json()['success'])

        with patch('portfolio.views.ask_groq') as mock_ask:
            mock_ask.return_value = {
                'reply': '### Skills\n- **Python**\n- **Django**',
                'model': 'llama-3.3-70b-versatile',
            }
            ok_resp = self.client.post(
                reverse('portfolio:chatbot_reply'),
                data=json.dumps(
                    {
                        'message': 'What skills does Nayab have?',
                        'history': [{'role': 'user', 'content': 'Hi'}],
                    }
                ),
                content_type='application/json',
            )
        self.assertEqual(ok_resp.status_code, 200)
        body = ok_resp.json()
        self.assertTrue(body['success'])
        self.assertEqual(body['model'], 'llama-3.3-70b-versatile')
        self.assertIn('**Django**', body['reply'])

    def test_project_cards_links_hidden_when_empty_and_open_in_new_tab_when_set(self):
        home_resp = self.client.get(reverse('portfolio:home'))
        self.assertEqual(home_resp.status_code, 200)
        # Empty URLs hide GitHub and Live Demo buttons cleanly
        self.assertNotContains(home_resp, '<span>GitHub</span>')
        self.assertNotContains(home_resp, '<span>Live Demo</span>')

        projects = list(Project.objects.filter(is_published=True))
        self.assertEqual(len(projects), 3)

        for project in projects:
            detail_url = reverse('portfolio:project_detail', args=[project.slug])
            self.assertContains(home_resp, detail_url)
            detail_resp = self.client.get(detail_url)
            self.assertEqual(detail_resp.status_code, 200)
            self.assertContains(detail_resp, escape(project.title))
            self.assertNotContains(detail_resp, 'View Source on GitHub')
            self.assertNotContains(detail_resp, 'Open Live Demo')

        # Updating only GitHub URL on card 1 shows GitHub button (new tab) and hides Live Demo
        first = projects[0]
        first.github_url = 'https://github.com/nayab/django-app'
        first.save()

        partial_home = self.client.get(reverse('portfolio:home'))
        self.assertContains(partial_home, 'href="https://github.com/nayab/django-app" target="_blank" rel="noopener noreferrer"')
        self.assertContains(partial_home, '<span>GitHub</span>')
        self.assertNotContains(partial_home, '<span>Live Demo</span>')

        # Adding Netlify Live Demo URL reveals Live Demo button opening in a new tab
        first.live_demo_url = 'https://nayab-app.netlify.app'
        first.save()

        updated_home = self.client.get(reverse('portfolio:home'))
        self.assertContains(updated_home, 'href="https://nayab-app.netlify.app" target="_blank" rel="noopener noreferrer"')
        self.assertContains(updated_home, '<span>Live Demo</span>')

        # Unpublishing removes the project from the public portfolio immediately
        first.is_published = False
        first.save()
        after_unpub = self.client.get(reverse('portfolio:home'))
        self.assertNotContains(after_unpub, escape(first.title))

    def test_admin_dashboard_is_private_and_enforces_backend_permissions(self):
        # 1. Anonymous public visitor hitting /admin/ is redirected to owner login
        anon_resp = self.client.get('/admin/')
        self.assertEqual(anon_resp.status_code, 302)
        self.assertIn('/login/?next=/admin/', anon_resp['Location'])

        anon_proj_resp = self.client.get('/admin/portfolio/project/add/')
        self.assertEqual(anon_proj_resp.status_code, 302)
        self.assertIn('/login/?next=/admin/portfolio/project/add/', anon_proj_resp['Location'])

        # 2. Authenticated customer and non-superuser staff are blocked with 403 Forbidden
        User.objects.create_user(username='customer1', password='CustomerPass123!')
        self.client.login(username='customer1', password='CustomerPass123!')

        cust_admin_resp = self.client.get('/admin/')
        self.assertEqual(cust_admin_resp.status_code, 403)
        self.assertContains(cust_admin_resp, 'Administrator Access Required', status_code=403)

        staff_only = User.objects.create_user(
            username='staff_non_owner',
            password='StaffPass123!',
            is_staff=True,
            is_superuser=False,
        )
        self.client.force_login(staff_only)
        self.assertEqual(self.client.get('/admin/').status_code, 403)

        # Public registration routes must not exist
        for reg_path in ('/register/', '/signup/', '/accounts/register/', '/accounts/signup/'):
            self.assertEqual(self.client.get(reg_path).status_code, 404)

        cust_home = self.client.get(reverse('portfolio:home'))
        self.assertNotContains(cust_home, '/admin/')
        self.assertNotContains(cust_home, 'Admin Dashboard')

        # 3. Authenticated owner superuser can sign in via POST /login/ (username or email)
        User.objects.create_superuser(
            username='owner_admin',
            email='owner@example.com',
            password='OwnerAdminPass123!',
        )
        self.client.logout()
        login_page = self.client.get(reverse('portfolio:login'))
        self.assertEqual(login_page.status_code, 200)
        self.assertNotContains(login_page, 'id="nkPreloader"')

        # Customer cannot sign in via /login/ even with valid credentials
        cust_login = self.client.post(
            reverse('portfolio:login'),
            data={'username': 'customer1', 'password': 'CustomerPass123!'},
        )
        self.assertEqual(cust_login.status_code, 200)
        self.assertContains(cust_login, 'restricted to the site owner administrator')

        # Owner signs in with email (and surrounding whitespace) and reaches /admin/
        email_login = self.client.post(
            reverse('portfolio:login'),
            data={'username': '  owner@example.com  ', 'password': 'OwnerAdminPass123!'},
        )
        self.assertRedirects(email_login, '/admin/', fetch_redirect_response=True)

        admin_home = self.client.get('/admin/')
        self.assertEqual(admin_home.status_code, 200)
        self.assertContains(admin_home, 'Gul E Nayab')

        project_changelist = self.client.get('/admin/portfolio/project/')
        self.assertEqual(project_changelist.status_code, 200)

        # Verify creating, editing, and deleting a project via Django Admin works
        create_resp = self.client.post(
            '/admin/portfolio/project/add/',
            data={
                'title': 'Admin Created Real Project',
                'slug': 'admin-created-real-project',
                'category': Project.CATEGORY_FULLSTACK,
                'short_description': 'Created directly in private Django Admin.',
                'detailed_description': 'Full stack project.',
                'key_features': 'Auth\nAdmin',
                'tech_stack': 'Python, Django, SQLite',
                'github_url': 'https://github.com/example/admin-created',
                'live_demo_url': 'https://demo.example.com',
                'is_starter_slot': False,
                'is_featured': True,
                'is_published': True,
                'display_order': 4,
            },
            follow=True,
        )
        self.assertEqual(create_resp.status_code, 200)
        created = Project.objects.get(slug='admin-created-real-project', is_published=True)

        # Edit project in Admin
        edit_resp = self.client.post(
            f'/admin/portfolio/project/{created.id}/change/',
            data={
                'title': 'Admin Updated Real Project',
                'slug': 'admin-created-real-project',
                'category': Project.CATEGORY_FULLSTACK,
                'short_description': 'Updated directly in private Django Admin.',
                'detailed_description': 'Full stack project.',
                'key_features': 'Auth\nAdmin',
                'tech_stack': 'Python, Django, SQLite',
                'github_url': 'https://github.com/example/admin-created',
                'live_demo_url': 'https://demo.example.com',
                'is_starter_slot': False,
                'is_featured': True,
                'is_published': True,
                'display_order': 4,
            },
            follow=True,
        )
        self.assertEqual(edit_resp.status_code, 200)
        created.refresh_from_db()
        self.assertEqual(created.title, 'Admin Updated Real Project')

        # Delete project in Admin
        del_resp = self.client.post(
            f'/admin/portfolio/project/{created.id}/delete/',
            data={'post': 'yes'},
            follow=True,
        )
        self.assertEqual(del_resp.status_code, 200)
        self.assertFalse(Project.objects.filter(pk=created.pk).exists())

        # Test creating multiple unlimited projects in Admin and editing/replacing links
        extra_resp = self.client.post(
            '/admin/portfolio/project/add/',
            data={
                'title': 'Second Admin Project',
                'slug': 'second-admin-project',
                'category': Project.CATEGORY_FRONTEND,
                'short_description': 'Netlify hosted frontend project.',
                'detailed_description': '',
                'key_features': '',
                'tech_stack': 'HTML, Tailwind CSS, JavaScript, Netlify',
                'github_url': 'https://github.com/nayab/second-project',
                'live_demo_url': 'https://second-project.netlify.app',
                'is_starter_slot': False,
                'is_featured': True,
                'is_published': True,
                'display_order': 5,
            },
            follow=True,
        )
        self.assertEqual(extra_resp.status_code, 200)
        self.assertTrue(
            Project.objects.filter(slug='second-admin-project', is_published=True).exists()
        )
        self.client.post(
            f'/admin/portfolio/project/{Project.objects.get(slug="second-admin-project").id}/delete/',
            data={'post': 'yes'},
            follow=True,
        )

        # Public homepage remains free of any Admin Dashboard links even for owner
        owner_home = self.client.get(reverse('portfolio:home'))
        self.assertNotContains(owner_home, '/admin/')
        self.assertNotContains(owner_home, 'Admin Dashboard')
