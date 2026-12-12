let banner = document.getElementById('c-banner');
{% if company.publicpage.banner_color %}
    banner.style.backgroundColor = "{{ company.publicpage.banner_color }}";
{% else %}
    banner.style.backgroundColor = "#315bd6";
{% endif %}
{% if company.publicpage.banner_font_color %}
    banner.style.color = '{{ company.publicpage.banner_font_color }}';
    document.getElementById('banner-company-link').style.color = '{{ company.publicpage.banner_font_color }}';
    document.getElementById('banner-tag-line').style.color = '{{ company.publicpage.banner_font_color }}';
{% else %}
    banner.style.color = 'white';
    document.getElementById('banner-company-link').style.color = 'white';
    document.getElementById('banner-tag-line').style.color = 'white';
{% endif %}
{% if company.publicpage.font %}
    let font = "{{ company.publicpage.font }}";
    let fontFamily = font.split('family=')[1];
    fontFamily = fontFamily.slice(0, fontFamily.indexOf('&'));
    fontFamily = fontFamily.replace(/\+/g, ' ');
    document.body.style.fontFamily = fontFamily;
{% else %}
    document.body.style.fontFamily = '"Zoho Puvi", system-ui, sans-serif';
{% endif %}