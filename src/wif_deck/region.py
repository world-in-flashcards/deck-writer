"""The Region note type: its pinned model id, its fields in their fixed order, its CSS and its card templates.

Anki stores a note's values as a positional list, so a field is only ever **appended** to ``FIELD_NAMES``, never
inserted, and ``MODEL_ID`` never changes: a new id makes a second note type in a learner's collection instead of
updating the first. A card is emitted only where its source field is non-empty.
"""

from __future__ import annotations

import genanki

from .markup import FINGERTIP_PX, NO_LEVEL
from .package import NoteType

MODEL_ID = 1734829105
# The names are labels only: Anki knows the note type and the deck by their ids, which never change.
MODEL_NAME = "Region (World in Flashcards)"


# The fields in their fixed order. Anki stores a note's values as a positional list, so a field is only ever appended:
# inserting one would shift every value after it in every note a learner already has.
FIELD_NAMES = [
    "placeEng",
    "placeOri",
    "capitalEng",
    "capitalOri",
    "placeIPA",
    "capitalIPA",
    "descFlag1",
    "descFlag2",
    "descFlag3",
    "descFlag4",
    "descFlag5",
    "flag1",
    "flag2",
    "flag3",
    "flag4",
    "flag5",
    "descEmblem1",
    "descEmblem2",
    "emblem1",
    "emblem2",
    "map",
    "note",
    "language",
    "category",
    "admin",
    "mem",
    "source",
    # The political status as a phrase: `sovereign state`, `oblast of Russia`.
    "status",
    # The unmasked twin of each flag and emblem, for the answer side. The question side must not spell its own answer,
    # so lettering naming the place is painted out; once the learner has answered, the card shows the picture as it
    # really is. Anki cannot compute one field's filename from another, so each slot has a twin field of its own.
    # Filled only where the two pictures differ; the backs fall back to the masked picture where it is empty, so an
    # empty one costs nothing and fires no card.
    "flag1Full",
    "flag2Full",
    "flag3Full",
    "flag4Full",
    "flag5Full",
    "emblem1Full",
    "emblem2Full",
    # The place's official or major languages other than those `language` names: four, then `and N more`, separated
    # by ` / ` as `language` is. Shown only in the backs' "More about" fold.
    "otherLanguages",
    # What international registries assign to the place itself, in this order: its ISO 3166-1 alpha-2, alpha-3 and
    # numeric codes (a country) or its ISO 3166-2 code (a subdivision), its ISO 4217 currency, its ITU calling code and
    # its IANA country-code top-level domain; `-` where no registry assigns it one of its own. Shown only in the backs'
    # "More about" fold.
    "iso3166_1Alpha2",
    "iso3166_1Alpha3",
    "iso3166_1Numeric",
    "iso3166_2",
    "currency",
    "callingCode",
    "ccTld",
    # The capital's coordinate: `lat, lon` in decimal degrees to six decimals, ` / `-separated in `capitalEng`'s order
    # for a split capital, `-` where the place has no capital. On no card template: `capitalDot` shows it.
    "capitalCoord",
    # Where the capital falls on the card's own `map` picture: one `<span class="capdot">` per city, positioned in
    # percentages of the picture, its coordinate beside it. Drawn over the map with CSS on the backs of the two capital
    # cards only; it fires no card.
    "capitalDot",
    # Pronunciation recordings of the native names: `[sound:]` tags, one per half of `placeOri` / `capitalOri` that has
    # a recording, in the halves' order. Beside the name wherever a card prints it, never where the name is the answer;
    # they fire no card.
    "placeAudio",
    "capitalAudio",
    # The same for the English names, `placeEng` and `capitalEng`.
    "placeEngAudio",
    "capitalEngAudio",
    # The `place -> map` card's question map: `<img src="NGA-b1.svg">`, a map several cards share - the country's
    # question map, a zoomed tile of it, or a country card's world region. Naming the file in a field keeps it in the
    # deck's media and its sync. Empty where no question map shows the place, and then no card fires.
    "questionMap",
    # The OpenStreetMap credit under the map, unfolded, as the OSM Foundation's attribution guideline asks: filled only
    # where the card's map or values use OpenStreetMap's data. It fires no card.
    "mapCredit",
    # The `capital -> place` front's caption: the capital's level, and any other place of the same level whose capital
    # has the same name. It fires no card.
    "descCapital",
    # Join keys for the people who maintain the deck, on no card template: `wifKey` is the entity's opaque key
    # (`T000123`), never reused and kept through every recode - the key a migration joins on; `regionCode` is the
    # card's current code (an ISO code, a GADM GID, a provisional or minted code), which moves when a card is recoded.
    "wifKey",
    "regionCode",
    # The place's area in km2 as its map draws it (inland water counted as land where its boundary dataset counts it),
    # measured in an equal-area projection. On no card template.
    "area",
    # Why each picture looks as it does: a short explanation per flag and emblem slot, shown only on the answer side
    # of that picture's own card, under the answer. It fires no card.
    "flagMeaning1",
    "flagMeaning2",
    "flagMeaning3",
    "flagMeaning4",
    "flagMeaning5",
    "emblemMeaning1",
    "emblemMeaning2",
    # The currencies' answer line with their English recordings: the `currency` cell's currencies, each followed by
    # its recording's `[sound:]` tag where it has one, one per distinct recording (ruled 2026-12-06). Shown in place
    # of `currency` on the back of `place -> currency` only, never in the fold; empty where no currency of the cell
    # is recorded. It fires no card.
    "currencyAudio",
    # The other places whose calling code is this one's too, by their English names (`Kazakhstan` on Russia's note,
    # the shared code after a name where the note has several), empty where the code is the note's alone: what makes
    # `calling code -> place` one-to-several with no special card (ruled 2026-12-06). It fires no card.
    "callingCodeShared",
    # What each currency of the `currency` cell is named after, where its own English Wikipedia article says so: one
    # plain sentence per currency, in the cell's order, separated by `<br>` (ruled 2026-12-17). Shown under the answer
    # of `place -> currency` and under the fold's Currency line only; empty where no currency of the cell has one. It
    # fires no card.
    "currencyOrigin",
]

# The suffix that turns an image field into the field holding its unmasked twin.
FULL_SUFFIX = "Full"


# --- templates ----------------------------------------------------------------
#
# A card is emitted only where its source field is non-empty. Every picture is bound by the terms of its source, so
# attribution is carried per note in `source`, which every back shows folded away.
#
# `.capdot` is the usual capital symbol, a dot inside a ring, in a blue the maps use nowhere else, on a white halo with
# a dark hairline: blue stays blue under red-green colour blindness, where a red dot turns the olive of a red fill.
#
# Night mode: the card and its text go dark, every picture sits on a light plate. The plate is a background and a
# box-shadow, never padding or a border, so a picture's box - which the capital dots are positioned in - does not move.
# A shadow takes no room, so each picture also gets the plate's width as a margin, or the plate covers the line above
# it; a map with dots takes it on its `.capmap` instead, its picture's margin kept at 0 so the dots stay put. Anki
# desktop marks night mode `nightMode`, AnkiDroid `night_mode`.
#
# A map is a `.wifmap` (`markup.map_field`): a shared base map and the card's transparent overlay in one grid cell, so
# both take one box; the plate goes on the wrapper, never on a picture in it, or the overlay's plate would hide the
# base. A masked flag or emblem is the same stack, its unmasked twin under the overlay of its paint.


# The question map's borders keep a readable width on a phone, which shows a question map at about 0.2-0.5x: the click
# card reads its map into the page, so CSS reaches its groups, and each solid border group, picked by its stroke
# colour, draws in screen pixels. The colours are the map renderer's context, sibling and maritime-border edges; the
# rings (`.wifrings`, which carry the sibling colour) and the judge's own inline style are left alone. On a phone the
# capital dot shrinks from 16 to 11 px.
QUESTION_MAP_STROKES = (("#a8a8a8", "0.6px"), ("#8c8c8c", "0.75px"), ("#9fb8c4", "0.5px"))

CSS = """
.card {
  font-family: -apple-system, "Segoe UI", system-ui, sans-serif;
  font-size: 22px;
  text-align: center;
  color: #202020;
  background-color: #fdfdfd;
}
.card img { max-width: 96%; max-height: 62vh; }
.native { font-size: 26px; color: #444; }
.meta { font-size: 15px; color: #777; margin-top: 0.6em; }
.ipa { font-size: 17px; color: #666; }
.domain { font-size: 34px; }
.currency { font-size: 28px; }
.corigin { font-size: 15px; line-height: 1.35; color: #555; margin: 0.4em auto 0; max-width: 30em; }
.mfact.corigin { margin-top: 0.1em; font-size: 14px; font-style: italic; }
.callcode { font-size: 34px; }
hr#answer { margin: 1em 0; border: none; border-top: 1px solid #ddd; }
.capmap { position: relative; display: inline-block; max-width: 96%; line-height: 0; margin-top: 0.6em; }
.card .capmap img { display: block; max-width: 100%; max-height: 62vh; }
.capdot { position: absolute; width: 16px; height: 16px; margin: -8px 0 0 -8px; border-radius: 50%;
  background: radial-gradient(circle closest-side, #0b3fa8 2.2px, #fff 2.6px 4px, #0b3fa8 4.4px 6.3px, #fff 6.7px);
  box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.6); }
.mem { font-size: 15px; font-style: italic; color: #555; margin-top: 0.4em; }
.why { font-size: 15px; line-height: 1.35; color: #333; margin: 0.7em auto 0; max-width: 30em; padding-top: 0.5em;
  border-top: 1px solid #ddd; }
.hint { font-size: 15px; margin-top: 0.6em; }
.hint a { color: #777; text-decoration: none; border-bottom: 1px dotted #999; }
.xlink { margin-top: 0.8em; }
details.more { font-size: 17px; margin-top: 1.2em; }
details.more summary { cursor: pointer; color: #777; font-size: 15px; }
.msub { font-size: 13px; text-transform: uppercase; letter-spacing: 0.06em; color: #999; margin: 1em 0 0.2em; }
.mpics { display: flex; flex-wrap: wrap; gap: 10px 16px; justify-content: center; align-items: flex-end; }
.mpic { max-width: 45%; }
.card .mpic img, .card .mpic .wifmap img { max-width: 100%; max-height: 16vh; }
.mfact { font-size: 15px; color: #555; }
.nightMode details.more summary, .night_mode details.more summary, .nightMode .mfact, .night_mode .mfact {
  color: #a8a8a8; }
.card .xlink img { max-width: 70%; max-height: 24vh; }
.card .pback img, .card .pback .wifmap img { max-height: 36vh; }
.card .xmap img { max-width: 96%; max-height: 36vh; }
details.src { font-size: 12px; color: #999; margin-top: 1.2em; overflow-wrap: anywhere; }
details.src summary { cursor: pointer; }
.nightMode.card, .night_mode.card, .nightMode .card, .night_mode .card { color: #e6e6e6; background-color: #2b2b2b; }
.nightMode .native, .night_mode .native { color: #cfcfcf; }
.nightMode .meta, .night_mode .meta, .nightMode .ipa, .night_mode .ipa { color: #a8a8a8; }
.nightMode .mem, .night_mode .mem { color: #c4c4c4; }
.nightMode .corigin, .night_mode .corigin { color: #c4c4c4; }
.nightMode .why, .night_mode .why { color: #d0d0d0; border-top-color: #444; }
/* Links in the folds keep their contrast on the dark card (the inspection of 2026-11-22: about 1.5:1 where a client
   leaves the default blue). */
.nightMode a, .night_mode a { color: #8ab4f8; }
.nightMode .hint a, .night_mode .hint a { color: #a8a8a8; border-bottom-color: #777; }
.nightMode hr#answer, .night_mode hr#answer { border-top-color: #555; }
.nolvl .lvl { display: none; }
.nolvl::first-letter { text-transform: uppercase; }
.nightMode img, .night_mode img { background-color: #fdfdfd; box-shadow: 0 0 0 6px #fdfdfd; border-radius: 2px;
  margin: 6px 0; }
.nightMode .capmap img, .night_mode .capmap img { margin: 0; }
.nightMode .capmap, .night_mode .capmap { margin-top: calc(0.6em + 6px); margin-bottom: 6px; }
.wifmap { display: inline-grid; max-width: 96%; line-height: 0; vertical-align: top; }
.card .wifmap img { grid-area: 1 / 1; display: block; max-width: 100%; max-height: 62vh; margin: 0; }
.card .capmap .wifmap { display: grid; max-width: 100%; }
.xlink .wifmap { max-width: 70%; }
.card .xlink .wifmap img { max-width: 100%; max-height: 24vh; }
.xmap .wifmap { max-width: 96%; }
.card .xmap .wifmap img { max-height: 36vh; }
.nightMode .wifmap img, .night_mode .wifmap img { background: none; box-shadow: none; border-radius: 0; margin: 0; }
.nightMode .wifmap, .night_mode .wifmap { background-color: #fdfdfd; box-shadow: 0 0 0 6px #fdfdfd;
  border-radius: 2px; margin: 6px 0; }
.nightMode .capmap .wifmap, .night_mode .capmap .wifmap { margin: 0; }
.qwrap svg { display: block; margin: 0.4em auto 0; touch-action: manipulation; cursor: crosshair; }
.qwrap svg path:not([data-code]), .qwrap svg use { pointer-events: none; }
.qwrap img.qlocsrc { display: none; }
.qwrap .qlocwrap { width: min(180px, 40%); margin: 6px auto 0; }
.qwrap .qlocwrap svg { display: block; width: 100%; margin: 0; cursor: default; border: 1px solid #bbb; }
.qwrap svg.qloc { pointer-events: none; }
.qwrap .picked, .qwrap .wrong, .qwrap .target { fill-opacity: 1 !important; vector-effect: non-scaling-stroke; }
.qwrap .picked, .qwrap .wrong { fill: #f2c14e !important; stroke: #7a5a00 !important; stroke-width: 1px !important; }
.qwrap .target { fill: #e05a47 !important; stroke: #7a2318 !important; stroke-width: 1.1px !important; }
.qwrap .rh.target, .qwrap .mk.target { fill: none !important; stroke: #e05a47 !important; stroke-width: 2px !important; }
.qwrap .rh.picked, .qwrap .rh.wrong, .qwrap .mk.picked, .qwrap .mk.wrong {
  fill: none !important; stroke: #f2c14e !important; stroke-width: 2px !important; }
.qwrap .tap { fill: #0b3fa8; stroke: #fff; stroke-width: 2px; vector-effect: non-scaling-stroke; }
__QMAP_STROKES__
.qstatus { display: none; font-size: 12px; color: #888; margin-top: 4px; }
.qstatus.err { display: block; color: #b3261e; }
.mapcredit { font-size: 11px; color: #999; margin-top: 2px; }
.mapcredit a { color: inherit; }
.verdict { font-size: 24px; font-weight: 600; margin: 8px 0 2px; }
.verdict.hit { color: #1d7a35; }
.verdict.miss { color: #b3261e; }
.verdict.none { color: #888; }
.nightMode .qwrap svg, .night_mode .qwrap svg { background-color: #fdfdfd; box-shadow: 0 0 0 6px #fdfdfd;
  margin-bottom: 8px; }
.nightMode .verdict.hit, .night_mode .verdict.hit { color: #6fcf8a; }
.nightMode .verdict.miss, .night_mode .verdict.miss { color: #ff8a80; }
@media (max-width: 500px) {
  .capdot { width: 11px; height: 11px; margin: -5.5px 0 0 -5.5px;
    background: radial-gradient(circle closest-side, #0b3fa8 1.5px, #fff 1.8px 2.75px, #0b3fa8 3px 4.3px, #fff 4.6px); }
}
""".strip().replace("__QMAP_STROKES__", "\n".join(
    f'.qwrap svg g[stroke="{colour}"]:not(.wifrings) path {{ vector-effect: non-scaling-stroke; stroke-width: {width}; }}'
    for colour, width in QUESTION_MAP_STROKES))

# The recordings: place audio beside the native place name, capital audio beside the native capital name,
# wherever a card prints that name - never where the name is the answer still to come. So every back
# carries them, and so does every front that prints a name: `capital -> place` the capital's,
# `place -> capital` and `place -> flag` the place's. Those backs show the name only through
# `{{FrontSide}}`, which carries the button with it, so they add none of their own: one button per name.
# Each is a section on its field, opened with no whitespace before it, so a card whose field is empty
# renders byte for byte as before. Autoplay is the user's deck option.
PLACE_AUDIO = "{{#placeAudio}} {{placeAudio}}{{/placeAudio}}"
CAPITAL_AUDIO = "{{#capitalAudio}} {{capitalAudio}}{{/capitalAudio}}"
# The English names' recordings: the same rule, beside `placeEng`
# and `capitalEng`.
PLACE_ENG_AUDIO = "{{#placeEngAudio}} {{placeEngAudio}}{{/placeEngAudio}}"
CAPITAL_ENG_AUDIO = "{{#capitalEngAudio}} {{capitalEngAudio}}{{/capitalEngAudio}}"
# The answer of `place -> currency`: the answer line, each button beside its own currency, where a currency of the
# cell is recorded, else the plain cell (ruled 2026-12-06 by Jens Nordmark (@nordmarj)). A button after the whole
# line would sit beside the wrong currency (`Indian rupee (INR) / Bhutanese ngultrum (BTN)`).
CURRENCY_ANSWER = "{{#currencyAudio}}{{currencyAudio}}{{/currencyAudio}}{{^currencyAudio}}{{currency}}{{/currencyAudio}}"
# What the currency is named after, under the answer of `place -> currency` and under the fold's Currency line, nowhere
# else (ruled 2026-12-17 by Jens Nordmark (@nordmarj)): never in `mem`, which shows on every back, nor in `note`. A cell
# of several currencies holds a sentence per currency, in the cell's order, each naming its own currency.
CURRENCY_ORIGIN = '{{#currencyOrigin}}<div class="corigin">{{currencyOrigin}}</div>{{/currencyOrigin}}'
# A name with its recordings, as a front prints it.
PLACE_NAMED = "{{placeEng}}" + PLACE_ENG_AUDIO + '<div class="native" data-eng="{{placeEng}}">{{placeOri}}' + PLACE_AUDIO + "</div>"
# The place's country, said under a place named on the front, once the card is answered (`place -> capital`).
PLACE_COUNTRY = '\n{{#admin}}<div class="meta">{{admin}}</div>{{/admin}}'
# A native name spelled exactly like the English one is not printed twice: each native line carries the English name it sits under in
# `data-eng`, and this script clears its text where the two are equal, keeping the recording's button and the IPA
# line - a line with no button left is hidden. No data changes: `placeOri` and `capitalOri` keep the name. Appended to
# every side that prints a native line; it runs again harmlessly where a back repeats `{{FrontSide}}`.
NATIVE_SAME_SCRIPT = r"""
<script>
(function () {
  document.querySelectorAll('.native[data-eng]').forEach(function (el) {
    var text = '';
    el.childNodes.forEach(function (n) { if (n.nodeType === 3) text += n.textContent; });
    if (!text.trim() || text.trim() !== el.getAttribute('data-eng').trim()) return;
    el.childNodes.forEach(function (n) { if (n.nodeType === 3) n.textContent = ''; });
    if (!el.querySelector('a, audio')) el.style.display = 'none';
  });
})();
</script>"""
CAPITAL_NAMED = "{{capitalEng}}" + CAPITAL_ENG_AUDIO + '<div class="native" data-eng="{{capitalEng}}">{{capitalOri}}' + CAPITAL_AUDIO + "</div>"

_PLACE_ANSWER = ("""
<hr id=answer>
<div>{{placeEng}}""" + PLACE_ENG_AUDIO + """</div>
<div class="native" data-eng="{{placeEng}}">{{placeOri}}""" + PLACE_AUDIO + """</div>
<div class="ipa">{{placeIPA}}</div>
<div class="meta">{{category}}{{#admin}} &middot; {{admin}}{{/admin}}</div>
<div class="meta">{{note}}</div>
{{#mem}}<div class="mem">{{mem}}</div>{{/mem}}
""").strip()

# The back of a card whose question was text or a map: the question repeated, then the answer.
_ANSWER_PLACE = "{{FrontSide}}\n" + _PLACE_ANSWER

# The country of a subdivision or dependency behind a button, on the fronts of the flag, emblem
# and capital -> place cards: a cue a learner asks
# for, never one shown. Never on `map -> place`, whose job is finding the region by geography.
# `admin` is empty on a sovereign state's card, so it gets no button. The markup is Anki's own
# `{{hint:}}` filter's, with a label: the filter's link would read "admin".
COUNTRY_HINT = ('{{#admin}}<div class="hint"><a href="#" onclick="this.style.display=\'none\';'
                'this.nextElementSibling.style.display=\'inline\';return false;">Show country</a>'
                '<span style="display:none">{{admin}}</span></div>{{/admin}}')

# The other side of the region on a picture card's back: its map under a flag or emblem, its first flag - unmasked
# where a twin exists - under the map, so each card ties the shape to the symbols. On a flag or emblem back the
# picture (`pback`) and the map under it (`xmap`) are capped alike at 36vh, the map up to the card's width: a picture
# at its full height over a small map leaves the map's panels a speck. The flag under a map stays small, a flag
# reading fine at that size.
# The OpenStreetMap credit, unfolded, under every map a card shows (`mapCredit`), as the OSM Foundation's attribution
# guideline asks: a section on the field, so a card whose map and
# values use none of OpenStreetMap's data renders as before. Outside a `.capmap` box, whose dots are placed in
# percentages of the picture.
MAP_CREDIT = '{{#mapCredit}}<div class="mapcredit">{{mapCredit}}</div>{{/mapCredit}}'
MAP_XLINK = '{{#map}}\n<div class="xlink xmap">{{map}}</div>' + MAP_CREDIT + '\n{{/map}}'
FLAG_XLINK = ('{{#flag1}}\n<div class="xlink">{{#flag1Full}}{{flag1Full}}{{/flag1Full}}'
              '{{^flag1Full}}{{flag1}}{{/flag1Full}}</div>\n{{/flag1}}')

# Every back ends with the note's licence trail, folded away: the credit travels with the picture, which is what
# CC BY and FOTW's terms ask.
SOURCES = '\n{{#source}}<details class="src"><summary>Sources</summary>{{source}}</details>{{/source}}'

# A profile of the place folded away above the sources, on every back: the capital where the back does not already
# name it, the languages and status, every flag and emblem unmasked with its caption, the map where the back does not
# already show it, and the registry facts, which no other template shows. Each part is a section on its field,
# so a note without it shows nothing; a `-` shows as itself, the decided none.
# The capital comes without its recordings: Anki's autoplay plays every sound on a back, folded or not, so a button
# here would speak the capital on every flag back.
_MORE_CAPITAL = ('{{#capitalEng}}<div class="msub">Capital</div><div>{{capitalEng}}</div>'
                 '<div class="native" data-eng="{{capitalEng}}">{{capitalOri}}</div><div class="ipa">{{capitalIPA}}</div>{{/capitalEng}}\n')
_MORE_ABOUT = ('{{#language}}<div class="msub">Languages</div><div>{{language}}</div>'
               '{{#otherLanguages}}<div class="meta">Also: {{otherLanguages}}</div>{{/otherLanguages}}{{/language}}\n'
               '{{#status}}<div class="msub">Status</div><div>{{status}}</div>{{/status}}\n')
_MORE_CODES = (
    '{{#iso3166_1Alpha2}}<div class="mfact">ISO 3166-1: {{iso3166_1Alpha2}} / {{iso3166_1Alpha3}} / '
    '{{iso3166_1Numeric}}</div>{{/iso3166_1Alpha2}}'
    '{{#iso3166_2}}<div class="mfact">ISO 3166-2: {{iso3166_2}}</div>{{/iso3166_2}}'
    '{{#currency}}<div class="mfact">Currency: {{currency}}</div>'
    '{{#currencyOrigin}}<div class="mfact corigin">{{currencyOrigin}}</div>{{/currencyOrigin}}{{/currency}}'
    '{{#callingCode}}<div class="mfact">Calling code: {{callingCode}}</div>{{/callingCode}}'
    '{{#ccTld}}<div class="mfact">Internet domain: {{ccTld}}</div>{{/ccTld}}')


def _more_pictures(role: str, caption: str, slots: int, title: str) -> str:
    """Every filled slot of a role, unmasked, each over its caption with the level label dropped."""
    def slot(i: int) -> str:
        pic = (f'<div class="mpic">{_unmasked(f"{role}{i}")}'
               f'<div class="meta {NO_LEVEL}">{{{{{caption}{i}}}}}</div></div>')
        # The first slot opens the whole part, so it is not wrapped again in its own section.
        return pic if i == 1 else f"{{{{#{role}{i}}}}}{pic}{{{{/{role}{i}}}}}"
    pics = "".join(slot(i) for i in range(1, slots + 1))
    return f'{{{{#{role}1}}}}<div class="msub">{title}</div><div class="mpics">{pics}</div>{{{{/{role}1}}}}\n'


def _more(capital: bool = True, map_unless: str | None = None, map_shown: bool = False) -> str:
    """The fold. ``capital`` False where the back names the capital already; ``map_shown`` where it shows the map;
    ``map_unless`` names the field whose filling shows it (the capital backs draw the map only with a dot)."""
    if map_shown:
        map_part = ""
    elif map_unless:
        map_part = (f'{{{{^{map_unless}}}}}{{{{#map}}}}<div class="msub">Map</div><div class="xmap">{{{{map}}}}</div>'
                    f'{MAP_CREDIT}{{{{/map}}}}{{{{/{map_unless}}}}}\n')
    else:
        map_part = '{{#map}}<div class="msub">Map</div><div class="xmap">{{map}}</div>' + MAP_CREDIT + '{{/map}}\n'
    return ('\n<details class="more"><summary>More about {{placeEng}}</summary>\n'
            + (_MORE_CAPITAL if capital else "") + _MORE_ABOUT
            + _more_pictures("flag", "descFlag", 5, "Flags") + _more_pictures("emblem", "descEmblem", 2, "Emblems")
            + map_part + _MORE_CODES + "\n</details>")

# The card's own map with a dot at the capital (`capitalDot`), appended to the backs of the two
# capital cards only - never the `map -> place` card. The field holds the dots' markup, absolutely
# positioned in percentages of the picture, so the box only has to be exactly the image's size: an
# inline block around a block image. A section on the field, opened with no whitespace before it, so a
# card whose field is empty renders byte for byte as before; on the back only, since on the front of
# `capital -> place` the map would name the answer.
CAPITAL_MAP = '{{#capitalDot}}\n<div class="capmap">{{map}}{{capitalDot}}</div>' + MAP_CREDIT + '\n{{/capitalDot}}'


# The click card, `place -> map` (ord 9), tested in Anki desktop, AnkiDroid and AnkiWeb. The front names the place
# over its question map (`questionMap`), read from the media file into the page so each region is a path keyed on its
# card code (the field's `data-code` names the card's own); the learner taps; the tap is carried to the back in a page
# variable (session and local storage as fallbacks), which judges it: a hit is a tap inside the region, or within a
# fingertip (`markup.FINGERTIP_PX`) of it in the sea or where the region is under 24 px on screen. The back cannot repeat
# `{{FrontSide}}`: the front's script would run again and clear the tap. A question map crops to its main map (the
# root's `data-wifq`) - a tile keeps its gutter, where a tap is no answer (`data-wifqtap`) - and shows the island rings
# the file hides from an `<img>`.
# The sea tint's edge colour, the map renderer's maritime-zone edge, written here so the deck writer need not import
# the renderer. Only the zone tint's group carries it as its stroke, which is how the click card drops the tint.
SEA_TINT_EDGE = "#c04a38"
_CLICK_READ = r"""
  var wrap = document.getElementById('qwrap');
  var status = document.getElementById('qstatus');
  var img0 = wrap.querySelector('img');
  var code = img0 ? img0.getAttribute('data-code') : '';
  var KEY = 'wifclick:' + code;
  function log(s) { status.textContent = s; }
  function fail(s) { status.textContent = s; status.className = 'qstatus err'; }
  function fit(svg) {
    var vb = svg.viewBox.baseVal, ar = vb.width / vb.height;
    function apply() {
      var w = Math.min(wrap.clientWidth || window.innerWidth, window.innerHeight * 0.62 * ar);
      svg.style.width = w + 'px';
      svg.style.height = (w / ar) + 'px';
    }
    apply();
    // One listener per page, replaced each card: Anki keeps the reviewer's page, and a listener left per card held
    // its map alive (the click test of 2026-11-12: a front 12 times slower after 2,000 cards).
    if (window.__wiffit) window.removeEventListener('resize', window.__wiffit);
    window.__wiffit = apply;
    window.addEventListener('resize', apply);
  }
  function prepare(svg) {
    svg.removeAttribute('width');
    svg.removeAttribute('height');
    var main = svg.getAttribute('data-wifq');
    if (main) { svg.setAttribute('viewBox', main); svg.setAttribute('data-tap', svg.getAttribute('data-wifqtap') || main); }
    var rings = svg.querySelector('.wifrings');
    if (rings) rings.removeAttribute('display');
    // No question map shows the sea tint (ruled 2026-11-20 by Jens Nordmark (@nordmarj)): the zone a shared base
    // tints for the back's answer map is dropped from the map read into the page, never from the file.
    var tint = svg.querySelectorAll('g[stroke="__SEA_TINT_EDGE__"]');
    for (var i = 0; i < tint.length; i++) tint[i].parentNode.removeChild(tint[i]);
    fit(svg);
    locate(svg);
  }
  // A subdivision's question shows its country's globe locator (ruled 2026-11-21 by Jens Nordmark (@nordmarj), on a
  // prototype: WF-AL's tile showed Futuna with no hint of where in the world it lies), borrowed from the shared base
  // its answer map draws: a hidden `<img class="qlocsrc">` in the field names the base (a `src` Anki rewrites on an
  // update import), its `data-loc` the base's size and the panel's box in it. A zoomed tile
  // draws it in its gutter's empty top slot, beside the tile preview, where a tap is no answer; a whole map shows it
  // small under the map, the map kept at its size.
  function locate(svg) {
    var src = wrap.querySelector('img.qlocsrc'), spec = src && src.getAttribute('data-loc');
    if (!spec) return;
    var a = spec.split(' '), base = src.getAttribute('src'), bw = +a[0], bh = +a[1], box = a.slice(2, 6).map(Number);
    var NS = 'http://www.w3.org/2000/svg';
    function panel(s) {
      s.setAttribute('viewBox', box.join(' '));
      s.setAttribute('class', 'qloc');
      var bg = document.createElementNS(NS, 'rect');
      bg.setAttribute('x', box[0]); bg.setAttribute('y', box[1]);
      bg.setAttribute('width', box[2]); bg.setAttribute('height', box[3]); bg.setAttribute('fill', '#fff');
      s.appendChild(bg);
      var im = document.createElementNS(NS, 'image');
      im.setAttribute('href', base); im.setAttribute('width', bw); im.setAttribute('height', bh);
      s.appendChild(im);
      return s;
    }
    var all = (svg.getAttribute('data-wifq') || '').split(' ').map(Number);
    var tap = (svg.getAttribute('data-wifqtap') || '').split(' ').map(Number);
    if (tap.length === 4 && all.length === 4 && tap[2] < all[2]) {
      var pad = all[3] * 0.022, gw = all[2] - tap[2] - 2 * pad, s = panel(document.createElementNS(NS, 'svg'));
      s.setAttribute('x', tap[2] + pad); s.setAttribute('y', pad);
      s.setAttribute('width', gw); s.setAttribute('height', Math.min(gw * box[3] / box[2], all[3] / 2 - 1.5 * pad));
      svg.appendChild(s);
    } else {
      var d = document.createElement('div');
      d.className = 'qlocwrap';
      d.appendChild(panel(document.createElementNS(NS, 'svg')));
      svg.parentNode.insertBefore(d, svg.nextSibling);
    }
  }
  function load(ready) {
    if (!img0) { fail('no question map in the field'); return; }
    var src = img0.getAttribute('src'), how = '';
    function inject(text) {
      var d = document.createElement('div');
      d.innerHTML = text;
      var s = d.querySelector('svg');
      if (!s) { fail('read ' + src + ' by ' + how + ' but found no map in it'); return; }
      img0.parentNode.replaceChild(s, img0);
      prepare(s);
      ready(s, how);
    }
    function viaXhr(err) {
      var x = new XMLHttpRequest();
      x.open('GET', src);
      x.onload = function () {
        if ((x.status === 200 || x.status === 0) && x.responseText) { how = 'XMLHttpRequest'; inject(x.responseText); }
        else fail('could not read ' + src + ': fetch ' + err + '; XMLHttpRequest status ' + x.status);
      };
      x.onerror = function () { fail('could not read ' + src + ': fetch ' + err + '; XMLHttpRequest error'); };
      x.send();
    }
    try {
      fetch(src).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
        .then(function (t) { how = 'fetch'; inject(t); }, function (e) { viaXhr(e && e.message || e); });
    } catch (e) { viaXhr(e && e.message || e); }
  }
""".replace("__SEA_TINT_EDGE__", SEA_TINT_EDGE)

CLICK_FRONT_SCRIPT = "<script>\n(function () {" + _CLICK_READ + r"""
  var store = {
    set: function (v) {
      window.__wifclick = window.__wifclick || {};
      window.__wifclick[KEY] = v;
      try { sessionStorage.setItem(KEY, v); } catch (e) {}
      try { localStorage.setItem(KEY, v); } catch (e) {}
    },
    clear: function () {
      if (window.__wifclick) delete window.__wifclick[KEY];
      try { sessionStorage.removeItem(KEY); } catch (e) {}
      try { localStorage.removeItem(KEY); } catch (e) {}
    }
  };
  store.clear();
  // Only the question on screen keeps a tap: every other card's entry goes (the inspection of 2026-11-22 found one
  // left per card ever answered, never removed).
  try {
    for (var i = localStorage.length - 1; i >= 0; i--) {
      var k = localStorage.key(i);
      if (k && k.indexOf('wifclick:') === 0) localStorage.removeItem(k);
    }
  } catch (e) {}
  // What a tap answers, from the elements under it (topmost first). A card's land wins over a ring drawn over it
  // (2026-11-12: MV-26's ring covered Male). A speck's mark (`mk`, an ordinary ring: ruled 2026-11-19 by Jens Nordmark
  // (@nordmarj), "I think we use cricles rather than the diamond") is the speck on the speck's own question only; on
  // any other the land under it answers. A tap in any drawn mark highlights that mark (``shown``), so the highlight
  // never tells the own one from another's; a mark drawn with no stroke (another card's ring already holds the speck)
  // is never shown for another's question.
  function resolveTap(under, code) {
    var land = null, ring = null, ownRing = null, inMark = null, own = null;
    for (var u = 0; u < under.length; u++) {
      var c = under[u].getAttribute && under[u].getAttribute('data-code');
      if (!c) continue;
      // By class word: a ring or marker picked by an earlier tap carries `picked` beside it.
      var k = ' ' + (under[u].getAttribute('class') || '') + ' ';
      if (k.indexOf(' mk ') >= 0) {
        if (!inMark && under[u].getAttribute('stroke') !== 'none') inMark = under[u];
        if (c === code && !own) own = under[u];
      }
      else if (k.indexOf(' rh ') >= 0) {
        if (!ring) ring = under[u];
        if (c === code && !ownRing) ownRing = under[u];
      }
      else if (!land) land = under[u];
    }
    // Where rings overlap, a tap inside the asked card's ring and another's is the asked card's, on its own question
    // only, as a speck's mark is (ruled 2026-11-19 by Jens Nordmark (@nordmarj)): the overlaps the zoomed tiles leave
    // (Hong Kong's ring and an island ring of China's, Timor-Leste's and Indonesia's). Land still wins over a ring.
    var el = own || land || ownRing || ring;
    return { el: el, shown: inMark || el };
  }
  // What a tap highlights: a ring or mark tapped stays the one element (above); land tapped highlights every land
  // element carrying its card's code, all its parts together, as the back fills the card - one island of an
  // archipelago highlighted alone would read as the answer, and a second tap would move it to the next island.
  function pickedSet(svg, shown) {
    if (!shown) return [];
    var k = ' ' + (shown.getAttribute('class') || '') + ' ';
    if (k.indexOf(' rh ') >= 0 || k.indexOf(' mk ') >= 0) return [shown];
    var c = shown.getAttribute('data-code');
    return Array.prototype.slice.call(svg.querySelectorAll('[data-code="' + c + '"]:not(.rh):not(.mk)'));
  }
  load(function (svg, how) {
    var NS = 'http://www.w3.org/2000/svg', mark = null, picked = [];
    log('map read by ' + how);
    svg.addEventListener('click', function (ev) {
      ev.preventDefault();
      ev.stopPropagation();
      var ctm = svg.getScreenCTM(), pt = svg.createSVGPoint();
      pt.x = ev.clientX; pt.y = ev.clientY;
      var p = pt.matrixTransform(ctm.inverse());
      var tap = (svg.getAttribute('data-tap') || '').split(' ').map(Number);
      if (tap.length === 4 && (p.x < tap[0] || p.y < tap[1] || p.x > tap[0] + tap[2] || p.y > tap[1] + tap[3])) return;
      var under = document.elementsFromPoint ? document.elementsFromPoint(ev.clientX, ev.clientY) : [ev.target];
      var got = resolveTap(under, code), el = got.el;
      var hit = el ? el.getAttribute('data-code') : null;
      picked.forEach(function (e) { e.classList.remove('picked'); });
      picked = pickedSet(svg, got.shown);
      picked.forEach(function (e) { e.classList.add('picked'); });
      if (!mark) { mark = document.createElementNS(NS, 'circle'); mark.setAttribute('class', 'tap'); svg.appendChild(mark); }
      mark.setAttribute('cx', p.x); mark.setAttribute('cy', p.y); mark.setAttribute('r', 6 / ctm.a);
      store.set(JSON.stringify({ x: p.x, y: p.y, scale: ctm.a, tapped: hit || null,
                                 tappedName: el ? el.getAttribute('data-name') : null }));
    }, true);
  });
})();
</script>"""

CLICK_BACK_SCRIPT = ("<script>\n(function () {" + _CLICK_READ + "\n  var TOL_PX = "
                     + str(FINGERTIP_PX) + r""", SMALL_PX = 2 * TOL_PX;
  var verdict = document.getElementById('verdict');
  function readTap() {
    var v = null;
    if (window.__wifclick && window.__wifclick[KEY]) v = window.__wifclick[KEY];
    if (!v) { try { v = sessionStorage.getItem(KEY); } catch (e) {} }
    if (!v) { try { v = localStorage.getItem(KEY); } catch (e) {} }
    return v ? JSON.parse(v) : null;
  }
  function nearBorder(path, p, tolUser) {
    if (path.isPointInStroke) {
      var old = path.getAttribute('style') || '';
      // Round joins and caps: a miter join on a sliver's sharp corner reaches far past the fingertip (2026-11-19: Vatican
      // City's 0.3 px hit path judged a tap 16 px away, on San Marino's mark, a hit).
      path.setAttribute('style', 'vector-effect:none;stroke-linejoin:round;stroke-linecap:round;stroke-width:'
                        + (2 * tolUser) + 'px');
      var r = path.isPointInStroke(p);
      path.setAttribute('style', old);
      return r;
    }
    var len = path.getTotalLength(), step = Math.max(tolUser / 2, len / 4000), best = Infinity;
    for (var s = 0; s <= len; s += step) {
      var q = path.getPointAtLength(s);
      best = Math.min(best, Math.hypot(q.x - p.x, q.y - p.y));
    }
    return best <= tolUser;
  }
  // A ring (`rh`) or a speck's mark (`mk`) drawn over the map; every other element carrying a card's code is its land
  // (`rg`, a drawn fill or a transparent hit path).
  function drawnOver(el) {
    var k = ' ' + (el.getAttribute('class') || '') + ' ';
    return k.indexOf(' rh ') >= 0 || k.indexOf(' mk ') >= 0;
  }
  // A region under 24 px is the card's whole drawn land, all its parts together, its ring and mark not counted (ruled
  // 2026-11-20 by Jens Nordmark (@nordmarj)): the larger side of the box round every land path of the card, in the
  // root's units, cut to the tap area - not each part on its own (the Ionian Islands: 85 px of 10 px islands) and not
  // a ring (Hong Kong's 30 px ring round 15 px of land).
  function landSpan(svg, targets) {
    var toRoot = svg.getScreenCTM().inverse(), box = null;
    var tap = (svg.getAttribute('data-tap') || '').split(' ').map(Number);
    targets.forEach(function (el) {
      if (drawnOver(el)) return;
      var bb = el.getBBox(), m = toRoot.multiply(el.getScreenCTM()), xs = [], ys = [];
      [[bb.x, bb.y], [bb.x + bb.width, bb.y], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y + bb.height]]
        .forEach(function (c) {
          var q = svg.createSVGPoint(); q.x = c[0]; q.y = c[1]; q = q.matrixTransform(m);
          xs.push(q.x); ys.push(q.y);
        });
      var b = [Math.min.apply(null, xs), Math.min.apply(null, ys), Math.max.apply(null, xs), Math.max.apply(null, ys)];
      if (tap.length === 4) {
        b = [Math.max(b[0], tap[0]), Math.max(b[1], tap[1]), Math.min(b[2], tap[0] + tap[2]), Math.min(b[3], tap[1] + tap[3])];
        if (b[2] < b[0] || b[3] < b[1]) return;      // a part outside the tap area is not drawn there
      }
      box = box ? [Math.min(box[0], b[0]), Math.min(box[1], b[1]), Math.max(box[2], b[2]), Math.max(box[3], b[3])] : b;
    });
    return box ? Math.max(box[2] - box[0], box[3] - box[1]) : 0;
  }
  load(function (svg, how) {
    var targets = Array.prototype.slice.call(svg.querySelectorAll('[data-code="' + code + '"]'));
    if (!targets.length) { fail('map read by ' + how + ', but the region is not on it'); return; }
    var t = readTap();
    if (!t) {
      targets.forEach(function (el) { el.classList.add('target'); });
      verdict.className = 'verdict none';
      verdict.textContent = 'No tap';
      return;
    }
    var p = svg.createSVGPoint();
    p.x = t.x; p.y = t.y;
    var mark = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    mark.setAttribute('class', 'tap');
    mark.setAttribute('cx', t.x); mark.setAttribute('cy', t.y); mark.setAttribute('r', 6 / t.scale);
    svg.appendChild(mark);
    var hitWrong = t.tapped && t.tapped !== code;
    var rootCTM = svg.getScreenCTM();
    function local(el) { return p.matrixTransform(rootCTM).matrixTransform(el.getScreenCTM().inverse()); }
    function unit(el) { return el.getScreenCTM().a / rootCTM.a; }
    // The card's ring counts only where the tap is on no other card's land (2026-11-12: MV-26's ring over Male); so
    // does its marker (`mk`), which the front already took as the card wherever the tap fell inside it (2026-11-19).
    var other = t.tapped && t.tapped !== code;
    var inside = t.tapped === code || (targets[0].isPointInFill
      ? targets.some(function (el) {
          return !(other && drawnOver(el)) && el.isPointInFill(local(el));
        }) : false);
    var small = landSpan(svg, targets) * t.scale < SMALL_PX, near = false;
    if (!inside) {
      for (var i = 0; i < targets.length && !near; i++) {
        if (drawnOver(targets[i])) continue;      // a fingertip is measured from the land, never a ring or a marker
        near = nearBorder(targets[i], local(targets[i]), TOL_PX / t.scale / unit(targets[i]));
      }
    }
    var hit = inside || (near && (!t.tapped || small));
    // The card tapped is marked wrong only on a miss (2026-11-20: a tap on Svalbard, judged a hit on Norway's question
    // through Norway's own ground under it, had marked Svalbard wrong as well).
    if (hitWrong && !hit) {
      svg.querySelectorAll('[data-code="' + t.tapped + '"]').forEach(function (el) { el.classList.add('wrong'); });
    }
    targets.forEach(function (el) { el.classList.add('target'); });
    verdict.className = 'verdict ' + (hit ? 'hit' : 'miss');
    verdict.textContent = hit ? (inside ? 'Hit' : 'Hit, within a fingertip')
                              : 'Missed' + (t.tappedName ? ' - you tapped ' + t.tappedName : '');
    log('map read by ' + how);
  });
})();
</script>""")

# The question map and the line a failure to read it writes, shown only then.
CLICK_MAP = '<div class="qwrap" id="qwrap">{{questionMap}}</div>\n<div class="qstatus" id="qstatus"></div>'


def _picture_answer(field: str, caption: str) -> str:
    """The back of a flag or emblem card: the picture **unmasked**, then the answer.

    The question side must not spell its own answer, so lettering is painted out and a
    `<text>` naming the region is removed. The answer side has the opposite requirement -
    the flag as it really is, patch and hole gone - and that is a different file, in the
    `...Full` field.

    **No `{{FrontSide}}` here.** Anki substitutes the whole front and cannot replace an
    element inside it, so keeping it would show the masked picture above the unmasked one:
    the same flag twice, and the answer text pushed off a phone screen. So these backs render
    the picture themselves. What a learner loses with it is the "Which place?" label.

    **The caption is repeated under the picture**, so a civil ensign or a state flag is not
    answered with nothing saying which flag it was; its level label is hidden as on the
    `place -> flag` back (`nolvl`): the answer names the place, the caption the picture.

    Where no twin exists - the picture had nothing taken out, as most have not - the field is
    empty and the back falls back to the picture the question used. It is the same picture,
    so nothing is lost.
    """
    return ('<div class="pback">' + _unmasked(field) + "</div>\n"
            + f'{{{{#{caption}}}}}<div class="meta {NO_LEVEL}">{{{{{caption}}}}}</div>{{{{/{caption}}}}}\n'
            + _PLACE_ANSWER + "\n" + _meaning(field) + MAP_XLINK + _more(map_shown=True) + SOURCES)


def _meaning(field: str) -> str:
    """Why the card's picture looks as it does, under the answer: `flag2` reads `flagMeaning2`. A section on the
    field, so a back whose field is empty renders byte for byte as before."""
    name = f"{field[:-1]}Meaning{field[-1]}"
    return f'{{{{#{name}}}}}<div class="why">{{{{{name}}}}}</div>\n{{{{/{name}}}}}'


def _unmasked(field: str) -> str:
    """The picture as published: the `...Full` twin where one exists, else the field itself."""
    return (f"{{{{#{field}{FULL_SUFFIX}}}}}{{{{{field}{FULL_SUFFIX}}}}}{{{{/{field}{FULL_SUFFIX}}}}}"
            f"{{{{^{field}{FULL_SUFFIX}}}}}{{{{{field}}}}}{{{{/{field}{FULL_SUFFIX}}}}}")


def _prompt(source_field: str, label: str, body: str) -> str:
    """Every template is wrapped in its source field, so a card exists only when that
    field is filled. This is what makes 'maps only' a config switch, not a code path."""
    return f"{{{{#{source_field}}}}}\n<div class=\"meta\">{label}</div>\n{body}\n{{{{/{source_field}}}}}"


def _templates() -> list[dict[str, str]]:
    templates: list[dict[str, str]] = []

    for i in (1, 2, 3):
        templates.append(
            {
                "name": f"flag{i} -> place",
                "qfmt": _prompt(f"flag{i}", "Which place?",
                                f"{{{{flag{i}}}}}<div class=\"meta\">{{{{descFlag{i}}}}}</div>\n{COUNTRY_HINT}"),
                "afmt": _picture_answer(f"flag{i}", f"descFlag{i}"),
            }
        )

    for i in (1, 2):
        templates.append(
            {
                "name": f"emblem{i} -> place",
                "qfmt": _prompt(
                    f"emblem{i}",
                    "Which place?",
                    f"{{{{emblem{i}}}}}<div class=\"meta\">{{{{descEmblem{i}}}}}</div>\n{COUNTRY_HINT}",
                ),
                "afmt": _picture_answer(f"emblem{i}", f"descEmblem{i}"),
            }
        )

    templates.append(
        {
            "name": "map -> place",
            "qfmt": _prompt("map", "Which place is highlighted?", "{{map}}" + MAP_CREDIT),
            "afmt": _ANSWER_PLACE + "\n" + FLAG_XLINK + _more(map_shown=True) + SOURCES,
        }
    )

    templates.append(
        {
            "name": "capital -> place",
            "qfmt": _prompt(
                "capitalEng",
                "Capital of which place?",
                # The level, and any other place of that level with a capital of the same name (`descCapital`).
                CAPITAL_NAMED + '\n{{#descCapital}}<div class="meta">{{descCapital}}</div>{{/descCapital}}\n'
                + COUNTRY_HINT,
            ),
            "afmt": _ANSWER_PLACE + CAPITAL_MAP + _more(capital=False, map_unless="capitalDot") + SOURCES,
        }
    )
    templates.append(
        {
            "name": "place -> capital",
            "qfmt": _prompt(
                "capitalEng",
                "Capital of:",
                PLACE_NAMED,
            ),
            # The back names the place's country under the place, or a subdivision's back would never say which
            # country it is in; a country card, `admin` empty, adds nothing.
            "afmt": "{{FrontSide}}" + PLACE_COUNTRY + """
<hr id=answer>
<div>{{capitalEng}}""" + CAPITAL_ENG_AUDIO + """</div>
<div class="native" data-eng="{{capitalEng}}">{{capitalOri}}""" + CAPITAL_AUDIO + """</div>
<div class="ipa">{{capitalIPA}}</div>
{{#note}}<div class="meta">{{note}}</div>{{/note}}
{{#mem}}<div class="mem">{{mem}}</div>{{/mem}}""" + CAPITAL_MAP + _more(capital=False, map_unless="capitalDot")
            + SOURCES,
        }
    )

    # `note` is on every back: it often explains the capital or its seat.
    # Recall the flag from the name, appended as ord 8 so no existing card's ord moves. Its reverse for the map is
    # `place -> map`, where the learner taps the region, rather than a self-graded "picture it" card.
    templates.append(
        {
            "name": "place -> flag",
            "qfmt": _prompt("flag1", "Flag of:", PLACE_NAMED),
            "afmt": ("{{FrontSide}}" + "\n<hr id=answer>\n"
                     + _unmasked("flag1")
                     + f'\n<div class="meta {NO_LEVEL}">{{{{descFlag1}}}}</div>'
                     + '\n{{#note}}<div class="meta">{{note}}</div>{{/note}}'
                     + '\n{{#mem}}<div class="mem">{{mem}}</div>{{/mem}}'
                     + _more() + SOURCES),
        }
    )

    # The click card, appended as ord 9: tap the region on its question map, the back judging the tap and showing the
    # card's own map (`CLICK_FRONT_SCRIPT`). The answer line sits above the judged question map, so Anki's scroll to
    # `#answer` lands on the tap and its verdict, never past them on `{{map}}`.
    templates.append(
        {
            "name": "place -> map",
            "qfmt": _prompt("questionMap", "Tap it on the map:", PLACE_NAMED + "\n" + CLICK_MAP + MAP_CREDIT
                            + "\n" + CLICK_FRONT_SCRIPT),
            "afmt": ('<div class="meta">Tap it on the map:</div>\n' + PLACE_NAMED + "\n<hr id=answer>\n" + CLICK_MAP
                     + '\n<div class="verdict" id="verdict"></div>\n' + CLICK_BACK_SCRIPT
                     + "\n{{map}}" + MAP_CREDIT
                     + '\n<div class="meta">{{category}}{{#admin}} &middot; {{admin}}{{/admin}}</div>'
                     + '\n{{#note}}<div class="meta">{{note}}</div>{{/note}}'
                     + '\n{{#mem}}<div class="mem">{{mem}}</div>{{/mem}}' + _more(map_shown=True) + SOURCES),
        }
    )

    # The fourth and fifth flags are asked too (the naval and state ensigns of a few countries), appended as ords 10
    # and 11 so no existing card's ord moves; the same cards as flags 1-3.
    for i in (4, 5):
        templates.append(
            {
                "name": f"flag{i} -> place",
                "qfmt": _prompt(f"flag{i}", "Which place?",
                                f"{{{{flag{i}}}}}<div class=\"meta\">{{{{descFlag{i}}}}}</div>\n{COUNTRY_HINT}"),
                "afmt": _picture_answer(f"flag{i}", f"descFlag{i}"),
            }
        )

    # The internet domain both ways, appended as ords 12 and 13 so no existing card's ord moves. The domain asks for
    # the place, with the usual place answer and the map under it; the place asks for the domain, named as
    # `place -> capital` names it, and its back leaves out `note`, which is about the place, not its domain.
    templates.append(
        {
            "name": "domain -> place",
            "qfmt": _prompt("ccTld", "Whose internet domain?", '<div class="domain">{{ccTld}}</div>\n' + COUNTRY_HINT),
            "afmt": _ANSWER_PLACE + "\n" + MAP_XLINK + _more(map_shown=True) + SOURCES,
        }
    )
    templates.append(
        {
            "name": "place -> domain",
            "qfmt": _prompt("ccTld", "Internet domain of:", PLACE_NAMED),
            "afmt": ("{{FrontSide}}" + PLACE_COUNTRY + '\n<hr id=answer>\n<div class="domain">{{ccTld}}</div>'
                     + '\n{{#mem}}<div class="mem">{{mem}}</div>{{/mem}}'
                     + _more() + SOURCES),
        }
    )

    # The currency, asked from the place, appended as ord 14 so no existing card's ord moves; one way only, as a
    # currency is often shared (the euro by 36 countries and territories). Named and answered as `place -> domain`;
    # the answer line with each recording beside its own currency where there is one (`CURRENCY_ANSWER`), and under it
    # what each currency is named after (`CURRENCY_ORIGIN`, 2026-12-17).
    templates.append(
        {
            "name": "place -> currency",
            "qfmt": _prompt("currency", "Currency of:", PLACE_NAMED),
            "afmt": ("{{FrontSide}}" + PLACE_COUNTRY + '\n<hr id=answer>\n<div class="currency">'
                     + CURRENCY_ANSWER + '</div>'
                     + '\n' + CURRENCY_ORIGIN
                     + '\n{{#mem}}<div class="mem">{{mem}}</div>{{/mem}}'
                     + _more() + SOURCES),
        }
    )

    # The calling code both ways, appended as ords 15 and 16 so no existing card's ord moves (ruled 2026-12-06 by Jens
    # Nordmark (@nordmarj)), named and answered as the domain cards. A code shared by several places (`+7` Russia and
    # Kazakhstan) asks on each of their notes, and each back names the others (`callingCodeShared`): one code, several
    # places, with no card of its own. The place's note on the place answer, as `domain -> place`; none on the code.
    templates.append(
        {
            "name": "calling code -> place",
            "qfmt": _prompt("callingCode", "Whose calling code?",
                            '<div class="callcode">{{callingCode}}</div>\n' + COUNTRY_HINT),
            "afmt": (_ANSWER_PLACE
                     + '\n{{#callingCodeShared}}<div class="meta">Also: {{callingCodeShared}}</div>{{/callingCodeShared}}'
                     + "\n" + MAP_XLINK + _more(map_shown=True) + SOURCES),
        }
    )
    templates.append(
        {
            "name": "place -> calling code",
            "qfmt": _prompt("callingCode", "Calling code of:", PLACE_NAMED),
            "afmt": ("{{FrontSide}}" + PLACE_COUNTRY + '\n<hr id=answer>\n<div class="callcode">{{callingCode}}</div>'
                     + '\n{{#mem}}<div class="mem">{{mem}}</div>{{/mem}}'
                     + _more() + SOURCES),
        }
    )

    for template in templates:
        for side in ("qfmt", "afmt"):
            if "data-eng=" in template[side]:
                template[side] += NATIVE_SAME_SCRIPT
    return templates


REGION = NoteType(model_id=MODEL_ID, name=MODEL_NAME, fields=tuple(FIELD_NAMES), templates=tuple(_templates()), css=CSS)


def build_model() -> genanki.Model:
    """A fresh genanki model of the Region note type."""
    return REGION.model()

