(function () {
    const fontUrl = JSON.parse(document.getElementById('widget-font-url').textContent);
    const family = new URL(fontUrl, document.baseURI).searchParams.get('family');
    if (family) {
        const name = family.split(/[:|]/)[0].replace(/["\\]/g, '');
        document.body.style.fontFamily = '"' + name + '", "Zoho Puvi", system-ui, sans-serif';
    }
})();
