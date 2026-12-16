from django.db import models
from django.utils.text import slugify


class SiteProfile(models.Model):
    """Stores personal portfolio profile details editable in Django Admin."""

    full_name = models.CharField(max_length=120, default='Nayab Khan')
    headline = models.CharField(
        max_length=160,
        default='AI Django Full Stack Web Developer',
    )
    hero_tagline = models.TextField(
        default=(
            'I design and build clean, scalable web applications with Python, '
            'Django, modern JavaScript, and responsive frontend architecture.'
        )
    )
    about_summary = models.TextField(
        default=(
            "I'm Nayab Khan, a passionate Django Full Stack Web Developer focused "
            'on turning real-world ideas into reliable, maintainable, and '
            'user-friendly web applications.'
        )
    )
    about_details = models.TextField(
        default=(
            'From designing normalized SQLite and relational database schemas '
            'in Django to crafting responsive interfaces with HTML, CSS, '
            'JavaScript, and Bootstrap, I enjoy working across the entire web '
            'stack. I also work with Firebase, Git & GitHub, and Netlify for '
            'modern workflows and deployment.'
        )
    )
    availability_status = models.CharField(
        max_length=160,
        default='Available for Web Development Projects & Full-Stack Roles',
    )
    location = models.CharField(
        max_length=120,
        blank=True,
        help_text='Optional city/country shown in About and Contact sections.',
    )
    email = models.EmailField(
        blank=True,
        help_text='Public contact email shown on your portfolio when filled.',
    )
    github_url = models.URLField(
        blank=True,
        help_text='Your real GitHub profile URL (leave blank until ready).',
    )
    linkedin_url = models.URLField(
        blank=True,
        help_text='Your real LinkedIn profile URL (leave blank until ready).',
    )
    profile_image = models.ImageField(
        upload_to='profile/',
        blank=True,
        null=True,
        help_text='Optional portrait photo for the About section.',
    )
    resume_file = models.FileField(
        upload_to='resume/',
        blank=True,
        null=True,
        help_text='Optional PDF resume/CV downloadable from the Hero section.',
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Site Profile'
        verbose_name_plural = 'Site Profile'

    def __str__(self):
        return f'{self.full_name} — {self.headline}'


class Skill(models.Model):
    """Technical skill displayed with an icon in the Skills section."""

    CATEGORY_BACKEND = 'backend'
    CATEGORY_FRONTEND = 'frontend'
    CATEGORY_CLOUD_TOOLS = 'cloud_tools'

    CATEGORY_CHOICES = [
        (CATEGORY_BACKEND, 'Backend & Core'),
        (CATEGORY_FRONTEND, 'Frontend & UI'),
        (CATEGORY_CLOUD_TOOLS, 'Cloud, Hosting & Workflow'),
    ]

    ICON_CHOICES = [
        ('python', 'Python'),
        ('django', 'Django'),
        ('html', 'HTML5'),
        ('css', 'CSS3'),
        ('javascript', 'JavaScript'),
        ('bootstrap', 'Bootstrap'),
        ('firebase', 'Firebase'),
        ('git', 'Git & GitHub'),
        ('netlify', 'Netlify'),
        ('code', 'Generic Code'),
    ]

    name = models.CharField(max_length=80)
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default=CATEGORY_BACKEND,
    )
    icon_key = models.CharField(
        max_length=30,
        choices=ICON_CHOICES,
        default='code',
    )
    description = models.CharField(max_length=180)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self):
        return f'{self.name} ({self.get_category_display()})'


class Project(models.Model):
    """Portfolio project card with optional GitHub and Live Demo URLs."""

    CATEGORY_FULLSTACK = 'fullstack'
    CATEGORY_BACKEND = 'backend'
    CATEGORY_FRONTEND = 'frontend'

    CATEGORY_CHOICES = [
        (CATEGORY_FULLSTACK, 'Full Stack'),
        (CATEGORY_BACKEND, 'Backend / Django'),
        (CATEGORY_FRONTEND, 'Frontend UI'),
    ]

    title = models.CharField(
        max_length=140,
        verbose_name='Project Name',
    )
    slug = models.SlugField(
        max_length=160,
        unique=True,
        blank=True,
        help_text='Auto-generated from project name if left blank.',
    )
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default=CATEGORY_FULLSTACK,
        verbose_name='Project Category',
    )
    short_description = models.TextField(
        verbose_name='Project Description',
        help_text='Summary shown on the project card.',
    )
    detailed_description = models.TextField(
        blank=True,
        help_text='Optional extended details shown on the project detail page.',
    )
    key_features = models.TextField(
        blank=True,
        help_text='Optional key features (one per line).',
    )
    tech_stack = models.CharField(
        max_length=220,
        verbose_name='Technologies Used',
        help_text='Comma-separated technologies, e.g. Python, Django, Tailwind CSS, SQLite',
    )
    thumbnail = models.ImageField(
        upload_to='projects/',
        blank=True,
        null=True,
        verbose_name='Project Screenshot',
        help_text='Upload a screenshot/preview image for this project.',
    )
    github_url = models.URLField(
        blank=True,
        verbose_name='GitHub Repository URL',
        help_text='Paste the GitHub repository URL directly from GitHub (leave blank to hide button).',
    )
    live_demo_url = models.URLField(
        blank=True,
        verbose_name='Netlify Live Website URL',
        help_text='Paste your Netlify live deployment URL (leave blank to hide button).',
    )
    is_starter_slot = models.BooleanField(
        default=False,
        help_text='Uncheck once replaced with your live project.',
    )
    is_featured = models.BooleanField(default=True)
    is_published = models.BooleanField(
        default=True,
        verbose_name='Publish / Unpublish Status',
        help_text='Checked = Published on public portfolio. Unchecked = Hidden draft.',
    )
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or 'project'
            slug = base_slug
            counter = 1
            while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse('portfolio:project_detail', args=[self.slug])

    def tech_list(self):
        return [item.strip() for item in self.tech_stack.split(',') if item.strip()]

    def feature_list(self):
        return [line.strip() for line in self.key_features.splitlines() if line.strip()]

    def __str__(self):
        return self.title


class Credential(models.Model):
    """Education and certification entries shown in the Education section."""

    TYPE_EDUCATION = 'education'
    TYPE_CERTIFICATION = 'certification'

    TYPE_CHOICES = [
        (TYPE_EDUCATION, 'Education'),
        (TYPE_CERTIFICATION, 'Certification'),
    ]

    title = models.CharField(max_length=160)
    institution = models.CharField(max_length=160)
    credential_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default=TYPE_EDUCATION,
    )
    period = models.CharField(
        max_length=80,
        help_text='e.g. 2022 – 2026 or Completed 2025',
    )
    description = models.TextField(blank=True)
    credential_url = models.URLField(
        blank=True,
        help_text='Optional real verification link for a certificate.',
    )
    is_placeholder = models.BooleanField(
        default=False,
        help_text='Uncheck after customizing with your real degree or certificate details.',
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self):
        return f'{self.title} — {self.institution}'


class Service(models.Model):
    """Services offered by Nayab Khan."""

    ICON_CHOICES = [
        ('fullstack', 'Full Stack Development'),
        ('frontend', 'Frontend & Responsive UI'),
        ('backend', 'Backend & Database'),
        ('deployment', 'Deployment & Git Workflow'),
    ]

    title = models.CharField(max_length=120)
    icon_key = models.CharField(
        max_length=30,
        choices=ICON_CHOICES,
        default='fullstack',
    )
    description = models.TextField()
    highlights = models.TextField(
        blank=True,
        help_text='Enter one service highlight per line.',
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'id']

    def highlight_list(self):
        return [line.strip() for line in self.highlights.splitlines() if line.strip()]

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    """Messages submitted through the portfolio contact form."""

    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=180)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        status = 'Read' if self.is_read else 'New'
        return f'[{status}] {self.subject} — {self.name}'
