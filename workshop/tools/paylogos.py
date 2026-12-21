"""Payment logos built from Simple Icons (CC0) plus a drawn Mastercard mark."""
import re

import os
SI = os.environ.get('SIMPLE_ICONS', 'node_modules/simple-icons/icons/')  # npm i simple-icons


def _path(name):
    s = open(SI + name + '.svg').read()
    return re.search(r'<path d="([^"]+)"', s).group(1)


P = {k: _path(k) for k in ['applepay', 'googlepay', 'paypal', 'visa', 'americanexpress', 'apple']}


def _inner(kind, w, h, color=None):
    """Logo drawn inside a w x h box (no background)."""
    if kind == 'mc':
        r = h * 0.3; cy = h / 2; c1 = w / 2 - r * 0.62; c2 = w / 2 + r * 0.62
        import math
        dy = math.sqrt(r * r - (0.62 * r) ** 2); m = w / 2
        return (f'<circle cx="{c1:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="#EB001B"/>'
                f'<circle cx="{c2:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="#F79E1B"/>'
                f'<path d="M{m:.2f} {cy - dy:.2f}A{r:.2f} {r:.2f} 0 0 1 {m:.2f} {cy + dy:.2f}A{r:.2f} {r:.2f} 0 0 1 {m:.2f} {cy - dy:.2f}Z" fill="#FF5F00"/>')
    name = {'visa': 'visa', 'amex': 'americanexpress', 'applepay': 'applepay', 'gpay': 'googlepay', 'paypal': 'paypal'}[kind]
    col = color or {'visa': '#1A1F71', 'amex': '#2E77BC', 'applepay': '#000000', 'gpay': '#3C4043', 'paypal': '#003087'}[kind]
    # how big the 24-unit glyph is drawn, per mark
    scale = {'visa': 1.25, 'amex': 0.92, 'applepay': 1.25, 'gpay': 1.25, 'paypal': 0.84}[kind] * h / 24
    s = 24 * scale
    return f'<svg x="{(w - s) / 2:.2f}" y="{(h - s) / 2:.2f}" width="{s:.2f}" height="{s:.2f}" viewBox="0 0 24 24"><path d="{P[name]}" fill="{col}"/></svg>'


TITLES = {'visa': 'Visa', 'mc': 'Mastercard', 'amex': 'American Express', 'applepay': 'Apple Pay', 'gpay': 'Google Pay', 'paypal': 'PayPal'}


def badge(kind, h=24):
    """Small acceptance badge: white card with border (Amex on its blue)."""
    w = round(h * 1.58)
    bg = '#ffffff'
    stroke = ' stroke="#d0d4da"'
    return (f'<svg role="img" aria-label="{TITLES[kind]}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="display: block; flex: none">'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="3.5" fill="{bg}"{stroke}/>'
            + _inner(kind, w, h) + '</svg>')


def badge_row(kinds=('visa', 'mc', 'amex', 'applepay', 'gpay', 'paypal'), h=24, gap=6, label='We accept'):
    return (f'<span role="list" aria-label="{label}" style="display: inline-flex; flex-wrap: wrap; align-items: center; gap: {gap}px">'
            + ''.join(f'<span role="listitem" style="display: flex">{badge(k, h)}</span>' for k in kinds) + '</span>')


def mark(kind, h, color):
    """Bare logo, no background, for use on a coloured button."""
    w = round(h * (3.0 if kind in ('applepay', 'gpay') else 1.0))
    return (f'<svg aria-hidden="true" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="display: block; flex: none">'
            + _inner(kind, w, h, color) + '</svg>')


def apple_pay_button_content(h=22, color='#ffffff'):
    """Apple logo + 'Pay', as on Apple's own button (no outline box)."""
    return (f'<svg aria-hidden="true" width="{h}" height="{h}" viewBox="0 0 24 24" style="display: block; flex: none; margin-top: -3px"><path d="{P["apple"]}" fill="{color}"/></svg>'
            f'<span style="font-size: {round(h * 0.95)}px; font-weight: 600; letter-spacing: -0.01em">Pay</span>')
