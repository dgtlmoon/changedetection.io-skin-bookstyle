# Bookstyle, a skin for changedetection.io

The "bookish" look for [changedetection.io](https://changedetection.io): quiet paper and ink with one
gold accent, Newsreader for headings, Hanken Grotesk for text and IBM Plex Mono for code and addresses.
Light and dark.

See other [skins/themes for changedetection.io here https://changedetection.io/themes](https://changedetection.io/themes)

Available as a pip package [https://pypi.org/project/changedetection.io-skin-bookstyle
](https://pypi.org/project/changedetection.io-skin-bookstyle)

![The watch list, light](https://raw.githubusercontent.com/dgtlmoon/changedetection.io-skin-bookstyle/master/docs/watch-list-light.png)
![The watch list, dark](https://raw.githubusercontent.com/dgtlmoon/changedetection.io-skin-bookstyle/master/docs/watch-list-dark.png)

A skin is a YAML file of values for changedetection.io's own CSS variables, plus its fonts.
changedetection.io checks every value and writes that stylesheet itself. What the variables do not reach
(the row's actions as links, the outlined labels, the wide add form, the tabs) is in a small stylesheet of
the skin's own, built from `scss/`. There is no markup or script in it, and it loads nothing.

## Install

It needs changedetection.io 0.71.2 or newer (the first release whose skins can bring a stylesheet). On an older one the skin is not offered in Settings, and the log says why.

With pip, into the same environment that runs changedetection.io, then restart it:

    pip install changedetection.io-skin-bookstyle

From a checkout, to work on it (edits to the YAML show on the next page load):

    pip install -e /path/to/changedetection.io-skin-bookstyle

With Docker, the image installs it at startup:

    environment:
      - EXTRA_PACKAGES=changedetection.io-skin-bookstyle

Then **Settings > UI Options > Skin > Bookstyle** and save. "Default" switches it off again.

## Changing it

Everything is in `cdio_skin_bookstyle/skins/bookstyle.yml`: the palette is listed at its top, `tokens`
apply to both modes, `light` and `dark` to one. The names are the variables of changedetection.io's
`static/styles/scss/parts/_variables.scss` without the leading `--`.

The rest is Sass, in `scss/`, built into `cdio_skin_bookstyle/skins/bookstyle/skin.css` (the built file
is what ships, so commit it with the source):

    npm install
    npm run build      # or: npm run watch

changedetection.io checks that file before serving it: no `@import`, no `url()` other than a `data:`
image or font, and no backslash escapes. Its selectors name changedetection.io's own markup, which can
change between versions; the variables are the part that is promised.

To make your own skin without a package, copy `bookstyle.yml` and the `bookstyle/` folder into the
`skins/` folder of your datastore under a new name, change the `id` and remove the `stylesheet:` line
(only a skin from an installed package can bring one).

## Tests

`tests/test_skin.py` loads the skin with changedetection.io's own skin code. The GitHub workflow runs it
inside the `dgtlmoon/changedetection.io` images (`:dev` and `:latest`) every day and on each push, and checks that the stylesheet and fonts are served.

    pytest tests/

## Licence

The skin is Apache-2.0. The fonts are separate works under the SIL Open Font License 1.1, see `NOTICE`.
