import re
from html.parser import HTMLParser
from random import choice

from django import template
from django.template.defaultfilters import stringfilter
from django.utils.safestring import mark_safe

from v1.core.rich_text import sanitize_rich_text

from frontend.views.integrations import INTEGRATION_FRONTEND_META_DICT

register = template.Library()

@register.filter
def rich_text_html(value):
    return mark_safe(sanitize_rich_text(value))


class HTML2Text(HTMLParser):
    text = ""

    def handle_data(self, data):
        self.text += data


AUTH_ARTWORK = (
    {
        'image': 'branding/auth/drum.webp',
        'title': 'Share what’s new.',
        'description': 'Publish product updates on a page your customers can follow.',
    },
    {
        'image': 'branding/auth/notes.webp',
        'title': 'Keep your releases in one place.',
        'description': 'Give customers a changelog for new features, improvements, and fixes.',
    },
    {
        'image': 'branding/auth/bell.webp',
        'title': 'Keep customers in the loop.',
        'description': 'Show your latest product updates right inside your app.',
    },
)


@register.simple_tag
def auth_artwork():
    return choice(AUTH_ARTWORK)


@register.simple_tag(takes_context=True)
def public_page_url(context):
    request = context['request']
    return request.session["public-page-url"]


@register.filter
@stringfilter
def extract_text_and_truncate(value):
    html_2_text = HTML2Text()
    html_2_text.feed(value)
    return html_2_text.text.strip()[:30]


@register.filter
def meta_description(value):
    html_2_text = HTML2Text()
    html_2_text.feed(value)
    return html_2_text.text.strip()[:300]


@register.filter
@stringfilter
def get_integration_meta(value, arg):
    return INTEGRATION_FRONTEND_META_DICT[arg][value]


@register.filter
@stringfilter
def ul_list(value):
    ul = '<ul>'
    for val in value.split('.'):
        if val:
            ul += f'<li>{val}.</li>'
    ul += '</ul>'
    return ul


@register.filter
@stringfilter
def replace_changelog_with_page(value):
    if 'Changelog' in value:
        value = value.replace('Changelog', 'Page')
    if 'changelog' in value:
        value = value.replace('changelog', 'page')
    return value


_STAFF_SECTIONS = {
    'frontend-staff-index': ('Publishing', 'Updates', 'frontend-staff-index'),
    'frontend-create-changelog': ('Publishing', 'Updates', 'frontend-staff-index'),
    'frontend-edit-changelog': ('Publishing', 'Updates', 'frontend-staff-index'),
    'frontend-view-changelog': ('Publishing', 'Updates', 'frontend-staff-index'),
    'frontend-view-links': ('Publishing', 'Links', 'frontend-view-links'),
    'frontend-create-link': ('Publishing', 'Links', 'frontend-view-links'),
    'frontend-edit-link': ('Publishing', 'Links', 'frontend-view-links'),
    'frontend-view-categories': ('Publishing', 'Categories', 'frontend-view-categories'),
    'frontend-create-category': ('Publishing', 'Categories', 'frontend-view-categories'),
    'frontend-edit-category': ('Publishing', 'Categories', 'frontend-view-categories'),
    'frontend-manage-pinned-changelog': ('Publishing', 'Pinned update', None),
    'frontend-manage-changelog-settings': ('Settings', 'Update settings', None),
    'frontend-manage-widget': ('Settings', 'Widget', None),
    'frontend-manage-public-page': ('Settings', 'Public page', None),
    'frontend-view-integrations': ('Settings', 'Integrations', 'frontend-view-integrations'),
    'frontend-edit-integrations': ('Settings', 'Integrations', 'frontend-view-integrations'),
    'frontend-integrations-embed': ('Settings', 'Integrations', 'frontend-view-integrations'),
    'frontend-view-users': ('Administration', 'Team', 'frontend-view-users'),
    'frontend-create-user': ('Administration', 'Team', 'frontend-view-users'),
    'frontend-edit-user': ('Administration', 'Team', 'frontend-view-users'),
    'frontend-profile-form': ('Administration', 'My profile', None),
    'frontend-company-form': ('Administration', 'Company', None),
    'frontend-billing-page': ('Administration', 'Billing', None),
}


_STAFF_DETAIL_DESCRIPTIONS = {
    'frontend-create-changelog': 'Write a release note and choose whether to publish it or keep it as a draft.',
    'frontend-edit-changelog': 'Revise this update, change its category, or adjust its publishing status.',
    'frontend-create-link': 'Add a destination to your company’s public links page.',
    'frontend-edit-link': 'Change the label or destination of this public link.',
    'frontend-create-category': 'Give related updates a shared label and color.',
    'frontend-edit-category': 'Change how this category is labeled across your updates.',
    'frontend-manage-pinned-changelog': 'Choose a published update to feature at the top of your public changelog.',
    'frontend-manage-changelog-settings': 'Set the content that appears at the end of every public update.',
    'frontend-manage-widget': 'Enable the widget and customize its banner, styles, and scripts. Enable the widget to load in your site or where you want it.',
    'frontend-manage-public-page': 'Customize your public changelog banner, logo, page size, and search visibility.',
    'frontend-edit-integrations': 'Configure how this integration connects to your workspace.',
    'frontend-integrations-embed': 'Follow these instructions to connect the integration to your workspace.',
    'frontend-create-user': 'Give a team member access to this workspace.',
    'frontend-edit-user': 'Update this team member’s account details.',
    'frontend-profile-form': 'Update your personal account details.',
    'frontend-company-form': 'Manage your company details and workspace identity.',
}


@register.simple_tag(takes_context=True)
def staff_location(context):
    from django.urls import reverse

    match = context['request'].resolver_match
    route = match.url_name if match else None
    group, name, parent = _STAFF_SECTIONS.get(route, ('Workspace', 'Tandora', None))
    return {
        'group': group,
        'description': _STAFF_DETAIL_DESCRIPTIONS.get(route),
        'name': name,
        'parent_url': reverse(parent) if parent and parent != route else '',
        'is_update_editor': route in ('frontend-create-changelog', 'frontend-edit-changelog'),
    }

@register.simple_tag
def category_pill_colors(color):
    """Use the more readable of black and white for a valid category color."""
    if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?', color):
        return None

    channels = color[1:]
    if len(channels) == 3:
        channels = ''.join(channel * 2 for channel in channels)
    rgb = [int(channels[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear_rgb = [
        value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
        for value in rgb
    ]
    luminance = sum(weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear_rgb))
    black_contrast = (luminance + 0.05) / 0.05
    white_contrast = 1.05 / (luminance + 0.05)
    return {'background': color, 'text': '#000' if black_contrast >= white_contrast else '#fff'}
