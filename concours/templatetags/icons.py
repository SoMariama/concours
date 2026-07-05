from django import template
from django.utils.safestring import mark_safe

register = template.Library()

# Jeu d'icônes linéaires (style "flat icon") en SVG inline, pour remplacer les
# émojis par un rendu sobre et administratif. viewBox 24x24, trait uniforme.
_ICONES = {
    'graduation': '<path d="M12 3 2 8l10 5 10-5-10-5Z"/><path d="M6 10.5V16c0 1.5 2.7 3 6 3s6-1.5 6-3v-5.5"/><path d="M22 8v6"/>',
    'document': '<path d="M7 3h7l5 5v13a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1Z"/><path d="M14 3v5h5"/><path d="M9 13h6"/><path d="M9 17h6"/>',
    'users': '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17.5" cy="9" r="2.3"/><path d="M15.7 14.2A5 5 0 0 1 21 19"/>',
    'pencil': '<path d="m4 20 1-4L16 5l3 3L8 19l-4 1Z"/><path d="m14 7 3 3"/>',
    'chart': '<path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M3 20h18"/>',
    'trophy': '<path d="M8 4h8v4a4 4 0 0 1-8 0V4Z"/><path d="M8 5H5a3 3 0 0 0 3 5"/><path d="M16 5h3a3 3 0 0 1-3 5"/><path d="M10 16h4l.6 4h-5.2l.6-4Z"/><path d="M9.5 20h5"/><path d="M12 13v3"/>',
    'lock': '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    'certificate': '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M7 8h10M7 11.5h6"/><path d="M9 17v3l3-1.5 3 1.5v-3"/>',
    'search': '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    'info': '<circle cx="12" cy="12" r="9"/><path d="M12 8h.01"/><path d="M11 11h1v6"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/>',
    'map-pin': '<path d="M12 21s7-6.5 7-11a7 7 0 1 0-14 0c0 4.5 7 11 7 11Z"/><circle cx="12" cy="10" r="2.3"/>',
    'check-circle': '<circle cx="12" cy="12" r="9"/><path d="m8.5 12.5 2.5 2.5 5-5"/>',
    'x-circle': '<circle cx="12" cy="12" r="9"/><path d="m9.5 9.5 5 5M14.5 9.5l-5 5"/>',
    'refresh': '<path d="M20 12a8 8 0 1 1-2.3-5.7"/><path d="M20 4v5h-5"/>',
    'arrow-left': '<path d="M19 12H5"/><path d="m11 18-6-6 6-6"/>',
    'send': '<path d="m3 11 18-8-8 18-2.5-7.5L3 11Z"/>',
    'inbox': '<path d="M4 12h4l2 3h4l2-3h4"/><path d="m4 12 1.5-7A2 2 0 0 1 7.4 3.5h9.2A2 2 0 0 1 18.5 5L20 12"/><path d="M4 12v6a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-6"/>',
    'plus': '<path d="M12 5v14M5 12h14"/>',
    'shield': '<path d="M12 3 5 6v5c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6l-7-3Z"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 6.5 8 6 8-6"/>',
    'wave': '<path d="M8 12a3 3 0 0 1 3-3M11 9V6a1.5 1.5 0 0 1 3 0v6M14 6.5a1.5 1.5 0 0 1 3 0V12M17 8a1.5 1.5 0 0 1 3 0v5c0 3-2 6-6 6h-1c-3 0-4.5-1-6-3l-2.5-3.5a1.4 1.4 0 0 1 2-2L8 12"/>',
}


@register.simple_tag
def icon(nom, css_class='icon'):
    chemin = _ICONES.get(nom)
    if chemin is None:
        return ''
    svg = (
        f'<svg class="{css_class}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{chemin}</svg>'
    )
    return mark_safe(svg)
