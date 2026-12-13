import nh3


ATTRIBUTES = {
    **nh3.ALLOWED_ATTRIBUTES,
    'a': nh3.ALLOWED_ATTRIBUTES['a'] | {'title', 'target'},
    'img': nh3.ALLOWED_ATTRIBUTES['img'] | {'title'},
}


def sanitize_rich_text(value):
    """Keep release formatting while removing active content and unsafe URLs."""
    return nh3.clean(
        str(value or ''),
        attributes=ATTRIBUTES,
        url_schemes={'http', 'https', 'mailto', 'tel'},
    )
