#!/usr/bin/env python3
"""Basic checks of the skin, made with changedetection.io's own skin code: what passes here is what the app accepts.

Needs changedetection.io importable and this package installed beside it (the app finds the skin through the
package's entry point, so this is a check of the packaging too).

    pytest tests/                 # where pytest is available
    python tests/test_skin.py     # anywhere else, such as inside the changedetection.io container
"""
import os
import re

SKIN_ID = 'bookstyle'
FONTS = ('hanken-grotesk.woff2', 'newsreader.woff2', 'newsreader-italic.woff2', 'ibm-plex-mono.woff2', 'ibm-plex-mono-medium.woff2')


def _skins():
    from changedetectionio import skins
    return skins


def _contrast(foreground, background):
    """WCAG contrast ratio of two #rrggbb colours."""
    def luminance(colour):
        channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    lighter, darker = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def test_skin_is_not_offered_to_an_older_app():
    """Under MINIMUM_APP_VERSION the package registers nothing, so the skin is not in Settings."""
    import changedetectionio
    import cdio_skin_bookstyle
    assert cdio_skin_bookstyle.register_skins()
    real = changedetectionio.__version__
    changedetectionio.__version__ = '0.71.1'
    try:
        assert cdio_skin_bookstyle.register_skins() is None
        assert (SKIN_ID, 'Bookstyle') not in _skins().available_skins()
    finally:
        changedetectionio.__version__ = real
    assert (SKIN_ID, 'Bookstyle') in _skins().available_skins()


def test_app_finds_the_skin_through_the_package():
    assert (SKIN_ID, 'Bookstyle') in _skins().available_skins()


def test_skin_passes_the_apps_checks():
    skins = _skins()
    # Raises SkinError, saying which line it is, for a variable the app does not have or a value it does not take
    skin = skins.load_skin(SKIN_ID)
    assert skin['id'] == SKIN_ID
    assert skin['light'] and skin['dark'], "both light and dark mode are styled"

    css = skins.skin_css(skin)
    assert f'html[data-skin="{SKIN_ID}"]' in css
    assert css.count('@font-face') == len(FONTS)
    # Nothing in it but variables and the font rules
    assert 'url(' not in re.sub(r'@font-face\{[^}]*\}', '', css)


def test_stylesheet_is_built_and_may_be_served():
    """The built skin.css is in the package, passes changedetection.io's checks and only styles this skin."""
    skins = _skins()
    # Raises when changedetection.io would not serve it
    directory, name, mimetype = skins.skin_asset_path(SKIN_ID, 'skin.css')
    assert mimetype == 'text/css'
    with open(os.path.join(directory, name), encoding='utf-8') as f:
        css = f.read()
    # Every rule is under the skin's own attribute
    for selector in re.findall(r'(?:^|\})([^{}@]+)\{', re.sub(r'@media[^{]*\{', '', css)):
        for one in selector.split(','):
            assert one.strip().startswith('html[data-skin=bookstyle]'), one
    # What it is for
    # (a row's actions as links were the skin's once, they are the app's own look now)
    for part in ('.tabs ul li', '.watch-tag-list', '#new-watch-form'):
        assert part in css, part


def test_fonts_are_packed_and_may_be_served():
    skins = _skins()
    for filename in FONTS:
        directory, name, mimetype = skins.skin_asset_path(SKIN_ID, filename)
        assert mimetype == 'font/woff2'
        path = os.path.join(directory, name)
        with open(path, 'rb') as f:
            assert f.read(4) == b'wOF2', f"{filename} is not a WOFF2 file"
        assert os.path.getsize(path) < 600 * 1024, f"{filename} has grown, was it cut down to the scripts it needs?"
    # Each font's licence travels with it
    for licence in ('OFL-HankenGrotesk.txt', 'OFL-Newsreader.txt', 'OFL-IBMPlexMono.txt'):
        assert os.path.isfile(os.path.join(directory, licence)), licence


def test_text_can_be_read_on_its_background():
    skin = _skins().load_skin(SKIN_ID)
    for mode in ('light', 'dark'):
        colours = skin[mode]
        for text, background in (('color-text', 'color-background'),
                                 ('color-text-on-page', 'color-background-page'),
                                 ('color-link', 'color-background'),
                                 ('color-text-input-description', 'color-background')):
            ratio = _contrast(colours[text], colours[background])
            assert ratio >= 4.5, f"{mode}: {text} on {background} has a contrast of {ratio:.2f}, under 4.5"


if __name__ == '__main__':
    failed = 0
    for name, test in sorted(globals().items()):
        if name.startswith('test_') and callable(test):
            try:
                test()
                print(f'PASSED {name}')
            except Exception as e:
                failed += 1
                print(f'FAILED {name}: {type(e).__name__}: {e}')
    raise SystemExit(1 if failed else 0)
