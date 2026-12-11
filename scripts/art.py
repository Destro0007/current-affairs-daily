"""Inline SVG art: logo, hero illustration, category stamps, small UI icons. No external files."""

LOGO = ('<svg class="logo" viewBox="0 0 48 48" width="40" height="40" aria-hidden="true">'
        '<rect x="5" y="8" width="38" height="36" rx="5" fill="#fffaf0" stroke="#221c15" stroke-width="2.5"/>'
        '<path d="M5 13a5 5 0 0 1 5-5h28a5 5 0 0 1 5 5v5H5z" fill="#e0661b" stroke="#221c15" stroke-width="2.5"/>'
        '<rect x="13" y="3" width="4" height="9" rx="2" fill="#221c15"/><rect x="31" y="3" width="4" height="9" rx="2" fill="#221c15"/>'
        '<path d="M13 36a11 11 0 0 1 22 0z" fill="#f2a541"/>'
        '<path d="M24 22v-3M15.5 25.5l-2-2M32.5 25.5l2-2M11 31H8M37 31h3" stroke="#e0661b" stroke-width="2.4" stroke-linecap="round"/>'
        '<path d="M10 36h28" stroke="#12664f" stroke-width="3" stroke-linecap="round"/></svg>')

# Sunrise over a stack of books, a folded newspaper and a pencil: the aspirant's morning.
HERO = '''<svg class="hero-art" viewBox="0 0 360 240" role="img" aria-label="Sunrise over books and a newspaper">
<defs><radialGradient id="sun" cx="50%" cy="100%" r="70%"><stop offset="0" stop-color="#ffd27a"/><stop offset="1" stop-color="#f2a541"/></radialGradient></defs>
<g stroke="#f2a541" stroke-width="5" stroke-linecap="round" opacity=".55">
<path d="M180 40v-26M120 58 104 38M240 58l16-20M83 100 58 88M277 100l25-12M70 150H42M290 150h28"/></g>
<circle cx="180" cy="160" r="96" fill="url(#sun)"/>
<path d="M30 200h300" stroke="#221c15" stroke-width="3" stroke-linecap="round"/>
<g stroke="#221c15" stroke-width="3" stroke-linejoin="round">
<rect x="58" y="170" width="150" height="28" rx="4" fill="#1d2b4f"/><path d="M70 177h126M70 191h126" stroke="#fffaf0" stroke-width="2" opacity=".5"/>
<rect x="68" y="144" width="132" height="26" rx="4" fill="#12664f"/><rect x="86" y="151" width="40" height="12" rx="2" fill="#fffaf0" stroke-width="2"/>
<rect x="62" y="118" width="124" height="26" rx="4" fill="#e0661b"/><path d="M150 118v26M160 118v26" stroke-width="2"/>
<g transform="rotate(-8 262 150)"><rect x="214" y="104" width="104" height="94" rx="3" fill="#fffaf0"/>
<path d="M214 104h104v22H214z" fill="#221c15"/><text x="266" y="121" fill="#fffaf0" font-family="Georgia,serif" font-weight="700" font-size="14" text-anchor="middle" stroke="none">ROZ NEWS</text>
<rect x="224" y="134" width="38" height="28" fill="#f2a541" stroke-width="2"/>
<path d="M270 136h38M270 146h38M270 156h30M224 172h84M224 182h70" stroke-width="2.5" stroke-linecap="round"/></g>
<g transform="rotate(32 120 98)"><rect x="70" y="92" width="100" height="12" rx="2" fill="#f2c14e"/><path d="M170 92l16 6-16 6z" fill="#fffaf0"/><path d="M182 96.5l4 1.5-4 1.5z" fill="#221c15" stroke="none"/><rect x="62" y="92" width="10" height="12" rx="2" fill="#e88aa0"/></g>
</g>
<g fill="#12664f"><circle cx="40" cy="60" r="3"/><circle cx="320" cy="40" r="2.5"/><circle cx="300" cy="210" r="2"/></g>
</svg>'''

_I = {
    "schemes": '<path d="M7 3h8l4 4v14H7z"/><path d="M15 3v4h4M10 13l2 2 4-4"/>',
    "economy": '<path d="M7 5h10M7 9h10M8 5c5.5 0 5.5 8 0 8H7l7 7"/>',
    "intl": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
    "defence": '<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "science": '<path d="M12 2c4 3 5 8 3 13H9C7 10 8 5 12 2z"/><circle cx="12" cy="9" r="1.6"/><path d="M9 15l-3 4h4M15 15l3 4h-4"/>',
    "environment": '<path d="M5 19c0-9 6-14 14-14 0 8-5 14-14 14z"/><path d="M5 19l8-8"/>',
    "health": '<path d="M3 12h4l2-4 3 8 2-4h7"/>',
    "agri": '<path d="M12 21V7M12 8c-3 0-4-3-4-5 3 0 4 2 4 5zM12 8c3 0 4-3 4-5-3 0-4 2-4 5zM12 14c-3 0-4-3-4-5 3 0 4 2 4 5zM12 14c3 0 4-3 4-5-3 0-4 2-4 5z"/>',
    "infra": '<rect x="6" y="3" width="12" height="13" rx="3"/><path d="M6 10h12M9 20l-2 2M15 20l2 2"/><circle cx="9" cy="13" r=".8"/><circle cx="15" cy="13" r=".8"/>',
    "awards": '<circle cx="12" cy="15" r="5"/><path d="M8 3l4 7 4-7M12 13v4"/>',
    "sports": '<path d="M7 4h10v4a5 5 0 0 1-10 0zM7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4M12 13v4M8 21h8"/>',
    "misc": '<path d="M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2M7 9h7M7 13h7"/>',
    "world": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "pdf": '<path d="M6 2h9l5 5v15H6z"/><path d="M14 2v6h6M12 11v7M9 15l3 3 3-3"/>',
    "quiz": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5V14"/><circle cx="12" cy="17" r=".6"/>',
    "share": '<circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.2 11l7.6-3.8M8.2 13l7.6 3.8"/>',
    "link": '<path d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1"/>',
}
CAT_COLOR = {"schemes": "#1d2b4f", "economy": "#12664f", "intl": "#2f6fae", "defence": "#5b5f2a", "science": "#7b3fa0",
             "environment": "#2e8b3c", "health": "#c0392b", "agri": "#9a6b12", "infra": "#3d5a6c", "awards": "#b8860b",
             "sports": "#e0661b", "misc": "#6b5d4b", "world": "#2f6fae"}


def icon(name, size=22):
    return (f'<svg class="ic" viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_I[name]}</svg>')


WHATSAPP = ('<svg class="ic" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3c-.2.3-.9.9-.9 2.2s1 2.6 1.1 2.7c.1.2 1.9 2.9 4.6 4 1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.5-.3z"/></svg>')
TELEGRAM = ('<svg class="ic" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M21.5 3.6 2.9 10.8c-1.3.5-1.2 1.2-.2 1.5l4.8 1.5 1.8 5.6c.2.6.1.9.8.9.5 0 .7-.2 1-.5l2.3-2.3 4.8 3.6c.9.5 1.5.2 1.7-.8l3.1-14.8c.3-1.3-.5-1.9-1.5-1.4zM8.6 13.4l9.6-6c.5-.3.9-.1.5.2l-8.2 7.4-.3 3.4z"/></svg>')

ORNAMENT = ('<svg class="orn" viewBox="0 0 240 14" aria-hidden="true"><path d="M0 7h100M140 7h100" stroke="currentColor" stroke-width="1.5"/>'
            '<path d="M120 1l6 6-6 6-6-6z" fill="currentColor"/><circle cx="106" cy="7" r="2" fill="currentColor"/><circle cx="134" cy="7" r="2" fill="currentColor"/></svg>')
