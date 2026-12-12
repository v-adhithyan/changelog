from html.parser import HTMLParser

from django import template
from django.template.defaultfilters import stringfilter

from frontend.views.integrations import INTEGRATION_FRONTEND_META_DICT

register = template.Library()

class HTML2Text(HTMLParser):
    text = ""

    def handle_data(self, data):
        self.text += data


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


@register.simple_tag(takes_context=True)
def staff_location(context):
    from django.urls import reverse

    match = context['request'].resolver_match
    route = match.url_name if match else None
    group, name, parent = _STAFF_SECTIONS.get(route, ('Workspace', 'Tandora', None))
    return {
        'group': group,
        'name': name,
        'parent_url': reverse(parent) if parent and parent != route else '',
        'is_update_editor': route in ('frontend-create-changelog', 'frontend-edit-changelog'),
    }
