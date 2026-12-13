from django import forms

from v1.widget.models import Embed


class WidgetForm(forms.ModelForm):
    javascript = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'mceNoEditor', 'data-code-mode': 'javascript'}),
    )
    css = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'mceNoEditor', 'data-code-mode': 'css'}),
    )

    class Meta:
        model = Embed
        fields = ['enabled', 'hide_banner', 'heading', 'compact_mode', 'css', 'javascript']
        widgets = {'heading': forms.TextInput()}

    def __init__(self, *args, **kwargs):
        super(WidgetForm, self).__init__(*args, **kwargs)
        self.fields['enabled'].label = 'Enable Widget'
