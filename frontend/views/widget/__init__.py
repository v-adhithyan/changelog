from django.http import Http404
from django.shortcuts import render
from django.urls import reverse
from django.utils.text import slugify
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.csrf import csrf_exempt

from frontend.constants import (WIDGET_DOES_NOT_EXIST,
                                WIDGET_CREATED_OR_EDITED_SUCCESSFULLY,
                                WIDGET_CODE_EDIT_WARNING)
from frontend.custom.decorators import is_authenticated
from frontend.custom.forms import TandoraForm
from frontend.custom.utils import get_company_from_slug_and_changelog_terminology, get_public_changelog_limit
from frontend.forms.widget import WidgetForm
from frontend.views.app.public_helpers import get_context_and_template_name
from v1.accounts.models import Company
from v1.widget.models import Embed

INITIAL_JAVASCRIPT = f'<script>\n /* {WIDGET_CODE_EDIT_WARNING} */ \n // Insert your code below \n </script>'
INITIAL_CSS = '{}'


@is_authenticated
def widget_form(request):
    extra = None

    company = request.user.company
    try:
        embed = company.embed
        embed_exists = True
    except Embed.DoesNotExist:
        embed = None
        embed_exists = False

    if not embed_exists:
        action = 'create'
        initial = {
            'javascript': INITIAL_JAVASCRIPT,
            'css': INITIAL_CSS
        }
    else:
        action = 'edit'
        initial = None

        if embed.enabled:
            public_page_url = reverse('frontend-public-widget', kwargs={'company': slugify(company.company_name)})
            extra = f'<i><a target="_blank" style="color:blue;text-decoration:underline;" ' \
                    f'href="{public_page_url}">Click here</a> to view widget.</i>'

    return TandoraForm(Embed, WidgetForm, action, 'staff_v2/postlogin_form.html',
                       reverse('frontend-manage-widget'), initial=initial) \
        .get_form(request, instance=embed, success_message=WIDGET_CREATED_OR_EDITED_SUCCESSFULLY,
                  error_message=WIDGET_DOES_NOT_EXIST, extra=extra)


def render_widget(request, company, changelog_terminology):
    try:
        company = get_company_from_slug_and_changelog_terminology(company, changelog_terminology)
        widget = company.embed
        if not widget.enabled:
            raise Embed.DoesNotExist
        changelog_limit = int(get_public_changelog_limit(company))
        changelogs = company.changelog_set.filter(
            published=True, deleted=False
        ).order_by('-created_at', '-pk').select_related('category')[:changelog_limit]

        context, _ = get_context_and_template_name(company)
        context.update({
            'widget': widget,
            'changelogs': changelogs,
            'page_title': f'{company} widget',
            'widget_javascript': (widget.javascript or '').strip(),
        })
        return render(request, 'public/widget.html', context)
    except (Company.DoesNotExist, Embed.DoesNotExist, IndexError):
        raise Http404


@csrf_exempt
@xframe_options_exempt
def public_widget(request, company):
    return render_widget(request, company, None)


@csrf_exempt
@xframe_options_exempt
def legacy_widget(request, company, changelog_terminology):
    if company.lower() == 'vriksham-pre-pregnancy-classes' or company.lower() == 'doctorparoma':
        return render_widget(request, company, None)
    else:
        raise Http404
