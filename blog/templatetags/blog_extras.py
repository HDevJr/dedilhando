from django import template
from django.utils.safestring import mark_safe
from django.utils.html import conditional_escape

register = template.Library()

COVER_MARKER = '[[COVER]]'

@register.simple_tag
def cover_figure(cover_url, title):
    """Gera o <figure> da capa."""
    title = conditional_escape(title or "")
    html = f'''
    <figure class="post-cover">
      <img src="{cover_url}" alt="Capa: {title}"
           loading="lazy" decoding="async"
           sizes="(max-width: 900px) 100vw, 900px">
    </figure>
    '''
    return mark_safe(html)

@register.filter
def inject_cover(body_html, cover_url):
    """
    Substitui [[COVER]] pelo <figure> da capa.
    Se a URL vier vazia, só remove o marcador.
    """
    if not isinstance(body_html, str):
        return body_html
    if not cover_url:
        return body_html.replace(COVER_MARKER, "")
    fig = f'''
    <figure class="post-cover">
      <img src="{cover_url}" alt="Capa"
           loading="lazy" decoding="async"
           sizes="(max-width: 900px) 100vw, 900px">
    </figure>
    '''
    return mark_safe(body_html.replace(COVER_MARKER, fig))

@register.filter
def has_cover_marker(body_html):
    """Retorna True se o Body contém [[COVER]]."""
    return isinstance(body_html, str) and ('[[COVER]]' in body_html)
