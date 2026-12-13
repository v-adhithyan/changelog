from django.db import models
from django.db.models.signals import pre_save
from django.template.loader import render_to_string

from v1.accounts.models import Company
from v1.widget.signals import remove_css_code_edit_warning


class Embed(models.Model):
    company = models.OneToOneField(Company, null=False, on_delete=models.CASCADE)
    css = models.TextField(blank=True, null=True)
    javascript = models.TextField(blank=True, null=True)
    hide_banner = models.BooleanField(default=True,
                                      help_text="Enable this if you don't want the banner to be shown in widget.")
    enabled = models.BooleanField(default=False)
    heading = models.TextField(
        default='Latest updates',
        blank=True,
        help_text='Shown at the top of the widget when the banner is hidden.',
    )
    compact_mode = models.BooleanField(
        default=True,
        help_text='Show short previews. Turn this off to show full updates and images.',
    )

    def get_default_embed_script(self):
        if not self.css or not self.javascript:
            return render_to_string("embed.html", {'color': self.color})

        return f"{self.css} {self.javascript}"

    def __str__(self):
        return f'enabled: {"Yes" if self.enabled else "No"}'

    class Meta:
        verbose_name = 'Embed Widget'
        verbose_name_plural = 'Embed Widget'


pre_save.connect(remove_css_code_edit_warning, sender=Embed)
