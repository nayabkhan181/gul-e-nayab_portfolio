from django import forms
from django.contrib import admin

from .models import (
    ContactMessage,
    Credential,
    Project,
    Service,
    SiteProfile,
    Skill,
)

admin.site.site_header = 'Gul E Nayab — Portfolio Admin'
admin.site.site_title = 'Gul E Nayab Admin'
admin.site.index_title = 'Manage Portfolio Content & Messages'


@admin.register(SiteProfile)
class SiteProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'headline', 'location', 'email', 'updated_at')
    fieldsets = (
        (
            'Identity & Hero',
            {
                'fields': (
                    'full_name',
                    'headline',
                    'hero_tagline',
                    'availability_status',
                )
            },
        ),
        (
            'About Section',
            {
                'fields': (
                    'about_summary',
                    'about_details',
                    'location',
                    'profile_image',
                    'resume_file',
                )
            },
        ),
        (
            'Real Links (Optional — Leave Blank Until Ready)',
            {
                'fields': ('email', 'github_url', 'linkedin_url'),
            },
        ),
    )


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'icon_key', 'display_order')
    list_filter = ('category',)
    list_editable = ('display_order',)
    search_fields = ('name', 'description')


class ProjectChangeListForm(forms.ModelForm):
    """Compact inline URL inputs for quick editing on the Projects list page."""

    class Meta:
        model = Project
        fields = '__all__'
        widgets = {
            'github_url': forms.URLInput(
                attrs={'placeholder': 'https://github.com/...', 'style': 'width: 190px;'}
            ),
            'live_demo_url': forms.URLInput(
                attrs={'placeholder': 'https://...netlify.app', 'style': 'width: 190px;'}
            ),
        }


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'category',
        'has_screenshot',
        'github_url',
        'live_demo_url',
        'is_published',
        'display_order',
    )
    list_filter = ('is_published', 'category', 'is_featured')
    list_editable = ('category', 'github_url', 'live_demo_url', 'is_published', 'display_order')
    search_fields = ('title', 'short_description', 'tech_stack')
    prepopulated_fields = {'slug': ('title',)}
    actions = ['publish_projects', 'unpublish_projects']

    def get_changelist_form(self, request, **kwargs):
        return ProjectChangeListForm
    fieldsets = (
        (
            'Project Details',
            {
                'fields': (
                    'title',
                    'short_description',
                    'thumbnail',
                    'tech_stack',
                    'category',
                    'is_published',
                )
            },
        ),
        (
            'Deployment & Repository Links',
            {
                'fields': ('github_url', 'live_demo_url'),
                'description': (
                    'Paste your GitHub repository URL and Netlify live website URL. '
                    'Leave a field blank to hide its button on the public portfolio.'
                ),
            },
        ),
        (
            'Additional Options & Ordering',
            {
                'classes': ('collapse',),
                'fields': (
                    'slug',
                    'detailed_description',
                    'key_features',
                    'is_featured',
                    'is_starter_slot',
                    'display_order',
                ),
            },
        ),
    )

    @admin.display(boolean=True, description='Screenshot')
    def has_screenshot(self, obj):
        return bool(obj.thumbnail)

    @admin.display(boolean=True, description='GitHub')
    def has_github(self, obj):
        return bool(obj.github_url)

    @admin.display(boolean=True, description='Netlify / Live')
    def has_demo(self, obj):
        return bool(obj.live_demo_url)

    @admin.action(description='Publish selected projects')
    def publish_projects(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description='Unpublish selected projects')
    def unpublish_projects(self, request, queryset):
        queryset.update(is_published=False)


@admin.register(Credential)
class CredentialAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'institution',
        'credential_type',
        'period',
        'is_placeholder',
        'display_order',
    )
    list_filter = ('credential_type', 'is_placeholder')
    list_editable = ('display_order',)
    search_fields = ('title', 'institution', 'description')


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'icon_key', 'display_order')
    list_editable = ('display_order',)
    search_fields = ('title', 'description')


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('name', 'email', 'subject', 'message', 'created_at')
    actions = ['mark_as_read', 'mark_as_unread']

    @admin.action(description='Mark selected messages as read')
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)

    @admin.action(description='Mark selected messages as unread')
    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
