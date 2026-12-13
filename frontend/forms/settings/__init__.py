from django import forms
from django.apps import apps

from frontend.constants import PUBLIC_PAGE_CHANGELOG_10_MULTIPLE_ERROR


class PublicPageForm(forms.ModelForm):

    def clean_changelog_limit(self):
        changelog_limit = self.cleaned_data.get('changelog_limit')
        if changelog_limit % 10 != 0:
            raise forms.ValidationError(PUBLIC_PAGE_CHANGELOG_10_MULTIPLE_ERROR)
        return changelog_limit

    class Meta:
        model = apps.get_model('v1', 'PublicPage')
        exclude = ('company', '_settings', 'font', )
        help_texts = {
            'banner_title': 'Optional. Replaces the company name in the public header.',
            'banner_tag_line': 'Optional. Leave blank to show a thin strip in the banner color.',
        }
