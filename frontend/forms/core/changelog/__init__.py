from html import unescape

from django import forms
from django.utils.html import strip_tags

from v1.categories.models import Category
from v1.core.models import Changelog, PinnedChangelog, ChangelogSettings
from v1.core.rich_text import sanitize_rich_text


class RichTextWidget(forms.Textarea):
    template_name = "staff_v2/rich_text_editor.html"
    is_rich_text = True

    def __init__(self):
        super().__init__(attrs={'data-rich-text': 'true'})

    def format_value(self, value):
        return sanitize_rich_text(value)


class ChangelogForm(forms.ModelForm):
    published = forms.BooleanField(required=False, label='Publish Now\t', initial=True)

    class Meta:
        model = Changelog
        fields = ('title', 'content', 'category', 'featured_image', 'published',)
        widgets = {'content': RichTextWidget()}

    def __init__(self, *args, **kwargs):
        super(ChangelogForm, self).__init__(*args, **kwargs)
        initial = kwargs.get('initial')
        request = initial['request']
        company_id = request.session['company-id']
        self.fields['category'] = forms.ModelChoiceField(queryset=Category.objects.filter(company__id=company_id,
                                                                                          deleted=False))

    def clean_content(self):
        content = sanitize_rich_text(self.cleaned_data['content'])
        if not unescape(strip_tags(content)).strip() and '<img ' not in content:
            raise forms.ValidationError('Enter some content for this update.')
        return content


class PinnedChangelogForm(forms.ModelForm):
    class Meta:
        model = PinnedChangelog
        fields = ('changelog',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        initial = kwargs.get('initial')
        request = initial['request']
        company_id = request.session['company-id']
        self.fields['changelog'] = forms.ModelChoiceField(
            queryset=Changelog.objects.filter(company__id=company_id,
                                              published=True, deleted=False).order_by('-created_at'))


class ChangelogSettingsForm(forms.ModelForm):

    class Meta:
        model = ChangelogSettings
        fields = ('auto_append_content',)
        widgets = {'auto_append_content': RichTextWidget()}

    def clean_auto_append_content(self):
        return sanitize_rich_text(self.cleaned_data['auto_append_content'])


class IncomingWebhookForm(forms.Form):
    title = forms.CharField(required=True, max_length=200)
    content = forms.CharField(widget=forms.TextInput)
