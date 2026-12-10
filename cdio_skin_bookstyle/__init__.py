"""
Bookstyle - a skin for changedetection.io: warm paper, ink and gold, set in the Literata book typeface.

Once this package is installed in the environment that runs changedetection.io, the skin can be picked
in Settings > UI > Skin. Nothing changes until it is picked.

A skin is a YAML file of colours and sizes for the app's own CSS variables, with no code and no CSS of
its own. This package is only the way to hand it out with pip: skins/bookstyle.yml and the folder
skins/bookstyle/ copied into the `skins` folder of a data directory work without it.
"""
import os

from changedetectionio.plugin_api import hookimpl

__version__ = '0.1.0'


@hookimpl
def register_skins():
    """The directory of this package's skins. Asked on page renders while a skin is selected."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skins')
