from django.core.management.base import BaseCommand

from portfolio.models import Credential, Project, Service, SiteProfile, Skill


class Command(BaseCommand):
    help = 'Seed initial portfolio profile, skills, starter project slots, education slots, and services.'

    def handle(self, *args, **options):
        if not SiteProfile.objects.exists():
            SiteProfile.objects.create(
                full_name='Nayab Khan',
                headline='AI Django Full Stack Web Developer',
                hero_tagline=(
                    'Building reliable, clean, and responsive web applications '
                    'from SQLite database models to interactive frontend interfaces.'
                ),
                about_summary=(
                    "Hi, I'm Nayab Khan — a Django Full Stack Web Developer "
                    'dedicated to writing clean, maintainable Python code and '
                    'crafting intuitive web experiences.'
                ),
                about_details=(
                    'I build full-stack web solutions powered by Python and Django '
                    'on the backend, paired with semantic HTML, modern CSS, '
                    'JavaScript, and Bootstrap on the frontend. I also integrate '
                    'Firebase services, manage codebases with Git & GitHub, and '
                    'deploy static frontends seamlessly on Netlify.'
                ),
                availability_status='Open to Full-Stack Opportunities & Freelance Projects',
            )
            self.stdout.write(self.style.SUCCESS('Created initial SiteProfile.'))

        skills_data = [
            (
                'Python',
                Skill.CATEGORY_BACKEND,
                'python',
                'Clean object-oriented programming, scripting, and backend logic.',
                1,
            ),
            (
                'Django',
                Skill.CATEGORY_BACKEND,
                'django',
                'MVT architecture, ORM models, Admin customization, auth, and forms.',
                2,
            ),
            (
                'HTML',
                Skill.CATEGORY_FRONTEND,
                'html',
                'Semantic, accessible markup structured for SEO and maintainability.',
                3,
            ),
            (
                'CSS',
                Skill.CATEGORY_FRONTEND,
                'css',
                'Responsive Grid/Flexbox layouts, custom properties, and smooth animations.',
                4,
            ),
            (
                'JavaScript',
                Skill.CATEGORY_FRONTEND,
                'javascript',
                'DOM manipulation, async fetch workflows, and interactive UI logic.',
                5,
            ),
            (
                'Bootstrap',
                Skill.CATEGORY_FRONTEND,
                'bootstrap',
                'Rapid mobile-first responsive grids, components, and clean utility styling.',
                6,
            ),
            (
                'Firebase',
                Skill.CATEGORY_CLOUD_TOOLS,
                'firebase',
                'Authentication, Firestore real-time data, and cloud app integration.',
                7,
            ),
            (
                'Git & GitHub',
                Skill.CATEGORY_CLOUD_TOOLS,
                'git',
                'Version control, branching workflows, pull requests, and collaboration.',
                8,
            ),
            (
                'Netlify',
                Skill.CATEGORY_CLOUD_TOOLS,
                'netlify',
                'Fast continuous deployment and hosting for modern frontend sites.',
                9,
            ),
        ]

        if not Skill.objects.exists():
            for name, category, icon_key, description, order in skills_data:
                Skill.objects.create(
                    name=name,
                    category=category,
                    icon_key=icon_key,
                    description=description,
                    display_order=order,
                )
            self.stdout.write(self.style.SUCCESS('Seeded 9 technical skills.'))

        if not Project.objects.exists():
            projects_data = [
                {
                    'title': 'Full Stack Django Web Application (Slot 1)',
                    'slug': 'full-stack-django-web-app-slot',
                    'category': Project.CATEGORY_FULLSTACK,
                    'short_description': (
                        'Starter project slot ready for your real Django full-stack '
                        'application. Edit title, description, screenshot, and real '
                        'GitHub/Live Demo links in Django Admin.'
                    ),
                    'detailed_description': (
                        'This starter slot demonstrates how your full-stack Django '
                        'projects appear on the portfolio. Log into Django Admin '
                        '(/admin/) to replace this text with your real project story, '
                        'upload a screenshot, and attach your real GitHub and Live Demo URLs.'
                    ),
                    'key_features': (
                        'Django MVT architecture with SQLite database\n'
                        'Responsive Bootstrap & custom CSS interface\n'
                        'User-friendly forms, validation, and Admin management'
                    ),
                    'tech_stack': 'Python, Django, SQLite, HTML, CSS, Bootstrap, JavaScript',
                    'is_starter_slot': True,
                    'is_featured': True,
                    'display_order': 1,
                },
                {
                    'title': 'Django Backend & Firebase Integration (Slot 2)',
                    'slug': 'django-firebase-integration-slot',
                    'category': Project.CATEGORY_BACKEND,
                    'short_description': (
                        'Starter slot reserved for a backend-focused or Firebase-connected '
                        'project. Update with your real repository and live deployment URL '
                        'from Django Admin.'
                    ),
                    'detailed_description': (
                        'Use this slot to showcase your Python/Django backend engineering, '
                        'authentication flows, or Firebase integration work. Uncheck '
                        '"Is starter slot" in Django Admin once customized.'
                    ),
                    'key_features': (
                        'Structured data modeling and clean view logic\n'
                        'Authentication and real-time cloud capabilities\n'
                        'Version-controlled workflow with Git & GitHub'
                    ),
                    'tech_stack': 'Python, Django, Firebase, Git & GitHub',
                    'is_starter_slot': True,
                    'is_featured': True,
                    'display_order': 2,
                },
                {
                    'title': 'Responsive Frontend Showcase on Netlify (Slot 3)',
                    'slug': 'responsive-frontend-netlify-slot',
                    'category': Project.CATEGORY_FRONTEND,
                    'short_description': (
                        'Starter slot for a modern responsive frontend project deployed on '
                        'Netlify. Replace with your real project details and live link anytime.'
                    ),
                    'detailed_description': (
                        'Showcase a responsive landing page, web interface, or interactive '
                        'JavaScript application here. Add your Netlify Live Demo link and '
                        'GitHub repository URL inside Django Admin.'
                    ),
                    'key_features': (
                        'Mobile-first responsive layout across screen sizes\n'
                        'Interactive JavaScript components and smooth transitions\n'
                        'Continuous deployment workflow via GitHub & Netlify'
                    ),
                    'tech_stack': 'HTML, CSS, JavaScript, Bootstrap, Netlify',
                    'is_starter_slot': True,
                    'is_featured': True,
                    'display_order': 3,
                },
            ]
            for item in projects_data:
                Project.objects.create(**item)
            self.stdout.write(self.style.SUCCESS('Seeded 3 starter project slots.'))

        if not Credential.objects.exists():
            credentials_data = [
                {
                    'title': 'Computer Science / Web Development Degree',
                    'institution': 'Update Your University or Institute in Django Admin',
                    'credential_type': Credential.TYPE_EDUCATION,
                    'period': 'Update Years in Admin',
                    'description': (
                        'Replace this editable entry in Django Admin with your real '
                        'degree, coursework, and academic achievements.'
                    ),
                    'is_placeholder': True,
                    'display_order': 1,
                },
                {
                    'title': 'Python & Django Full Stack Development',
                    'institution': 'Update Your Training Provider / Certificate Issuer',
                    'credential_type': Credential.TYPE_CERTIFICATION,
                    'period': 'Update Year in Admin',
                    'description': (
                        'Covers Python programming, Django MVT architecture, SQLite '
                        'databases, HTML/CSS/JavaScript, and Git version control.'
                    ),
                    'is_placeholder': True,
                    'display_order': 2,
                },
                {
                    'title': 'Responsive Frontend & Cloud Deployment',
                    'institution': 'Update Your Certificate Issuer in Django Admin',
                    'credential_type': Credential.TYPE_CERTIFICATION,
                    'period': 'Update Year in Admin',
                    'description': (
                        'Focused on semantic HTML, modern CSS, Bootstrap responsive '
                        'layouts, Firebase basics, and Netlify deployment.'
                    ),
                    'is_placeholder': True,
                    'display_order': 3,
                },
            ]
            for item in credentials_data:
                Credential.objects.create(**item)
            self.stdout.write(self.style.SUCCESS('Seeded editable education & certification slots.'))

        if not Service.objects.exists():
            services_data = [
                {
                    'title': 'Full Stack Django Web Apps',
                    'icon_key': 'fullstack',
                    'description': (
                        'End-to-end web application development combining Python/Django '
                        'backends with responsive, intuitive frontends.'
                    ),
                    'highlights': (
                        'Custom Django models, views, and templates\n'
                        'User authentication & Django Admin dashboards\n'
                        'Clean, maintainable project architecture'
                    ),
                    'display_order': 1,
                },
                {
                    'title': 'Responsive Frontend Design',
                    'icon_key': 'frontend',
                    'description': (
                        'Pixel-clean, mobile-first websites crafted with semantic HTML, '
                        'modern CSS, JavaScript, and Bootstrap.'
                    ),
                    'highlights': (
                        'Cross-device responsive layouts\n'
                        'Smooth animations and interactive UI controls\n'
                        'Accessible, fast-loading pages'
                    ),
                    'display_order': 2,
                },
                {
                    'title': 'Database & Firebase Integration',
                    'icon_key': 'backend',
                    'description': (
                        'Structured SQLite database schemas with Django ORM as well as '
                        'Firebase integration for modern web features.'
                    ),
                    'highlights': (
                        'Clean relational schema design\n'
                        'Validated contact & data-entry forms\n'
                        'Firebase Auth and cloud data integration'
                    ),
                    'display_order': 3,
                },
                {
                    'title': 'Version Control & Deployment',
                    'icon_key': 'deployment',
                    'description': (
                        'Organized Git & GitHub workflows and reliable frontend hosting '
                        'with Netlify for smooth shipping.'
                    ),
                    'highlights': (
                        'Clean Git commit history & repository setup\n'
                        'Netlify continuous deployment pipelines\n'
                        'Beginner-friendly documentation & handoff'
                    ),
                    'display_order': 4,
                },
            ]
            for item in services_data:
                Service.objects.create(**item)
            self.stdout.write(self.style.SUCCESS('Seeded 4 services.'))

        self.stdout.write(self.style.SUCCESS('Portfolio seeding complete.'))
