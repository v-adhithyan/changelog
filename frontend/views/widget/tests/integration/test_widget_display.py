import pytest
from django.urls import reverse
from django.utils.text import slugify

from v1.accounts.models import Company, User
from v1.categories.models import Category
from v1.core.models import Changelog
from v1.widget.models import Embed


@pytest.fixture
def widget_with_release(db):
    owner = User.objects.create(name='Widget owner', email='widget-owner@example.com')
    company = Company.objects.create(admin=owner, company_name='WidgetDemo')
    category = Category.objects.create(company=company, name='Feature', color='#284BB0')
    release = Changelog.objects.create(
        company=company,
        category=category,
        title='A new release',
        slug='a-new-release',
        content='<p><strong>Rich release content.</strong></p>',
        featured_image='widget-test/cover.png',
        published=True,
        created_by=owner,
        last_edited_by=owner,
    )
    widget = Embed.objects.create(company=company, enabled=True)
    return widget, release


def test_widget_defaults_to_heading_and_compact_mode(client, widget_with_release):
    widget, release = widget_with_release
    assert widget.heading == 'Latest updates'
    assert widget.compact_mode is True

    response = client.get(reverse('frontend-public-widget', args=[widget.company.slug()]))

    assert response.status_code == 200
    html = response.content.decode()
    assert '<h1>Latest updates</h1>' in html
    assert 'id="c-banner"' not in html
    assert reverse('frontend-view-changelog-as-public', args=[
        widget.company.slug(), slugify(widget.company.changelog_terminology), release.slug,
    ]) in html
    assert 'class="widget-release-excerpt"' in html
    assert 'Rich release content.' in html
    assert '<strong>Rich release content.</strong>' not in html
    assert 'widget-test/cover.png' not in html


@pytest.mark.parametrize('hide_banner', [True, False])
def test_full_widget_renders_content_and_images(client, widget_with_release, hide_banner):
    widget, _ = widget_with_release
    widget.heading = 'Product news'
    widget.hide_banner = hide_banner
    widget.compact_mode = False
    widget.save()

    response = client.get(reverse('frontend-public-widget', args=[widget.company.slug()]))

    assert response.status_code == 200
    html = response.content.decode()
    assert ('<h1>Product news</h1>' in html) is hide_banner
    assert ('id="c-banner"' in html) is not hide_banner
    assert 'class="widget-release-excerpt"' not in html
    assert '<strong>Rich release content.</strong>' in html
    assert 'widget-test/cover.png' in html
