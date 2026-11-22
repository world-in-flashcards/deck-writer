"""The contract between the fields a generator writes and the templates that read them.

The templates' CSS styles these class names and the click card's script reads these attributes, so a generator
writes its fields through these helpers and constants rather than spelling the markup itself.
"""

from __future__ import annotations

# A map's pictures stacked in one grid cell - a frame's base and the card's overlay, or the card's whole map alone -
# so a webview sizes them as one. An absolutely placed overlay was shortened by AnkiDroid's image max-height.
MAP_STACK_CLASS = "wifmap"

# A caption's level label ("Flag of a subdivision") sits in a `lvl` span; a back that names the place already hides
# it through the `nolvl` class on the caption's container.
LEVEL_CLASS = "lvl"
NO_LEVEL = "nolvl"

# One capital dot, drawn by CSS over the map: a `<span class="capdot">` positioned in percent of the map's box.
CAPDOT_CLASS = "capdot"

# The click card's fingertip: a tap this many CSS pixels from a region still counts as on it. The back's script
# judges with it, and a generator planning question maps measures with the same reach.
FINGERTIP_PX = 12


def img(basename: str) -> str:
    """One picture by its media basename."""
    return f'<img src="{basename}">'


def map_field(*basenames: str) -> str:
    """``("NGA-b1.svg", "NG-LA-o.svg")`` -> the two stacked, base first; one basename -> it alone, in the wrapper."""
    if not basenames:
        raise ValueError("a map field names at least one picture")
    return f'<span class="{MAP_STACK_CLASS}">' + "".join(img(b) for b in basenames) + "</span>"
