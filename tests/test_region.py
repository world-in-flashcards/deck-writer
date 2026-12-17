"""The Region note type's templates, CSS and click-card scripts, read as Anki would be given them.

Nothing here launches or contacts Anki. The click-card tests run the scripts' functions under Node where it is
installed, and skip otherwise.
"""

import json
import re

from wif_deck.region import MODEL_ID, _templates


def test_the_flag_back_hides_the_level_label_and_keeps_the_caption():
    # The place is named already on `place -> flag`, so its back drops the caption's level label.
    from wif_deck.region import CSS, NO_LEVEL, build_model

    templates = build_model().templates
    assert f'<div class="meta {NO_LEVEL}">{{{{descFlag1}}}}</div>' in templates[8]["afmt"]
    assert ".nolvl .lvl { display: none; }" in CSS and ".nolvl::first-letter" in CSS
    for front in templates[:5]:   # the picture questions keep it
        assert NO_LEVEL not in front["qfmt"]
    # The five picture backs repeat their caption under the picture, level label hidden, so a civil ensign is not
    # answered with nothing saying which flag it was.
    captions = ["descFlag1", "descFlag2", "descFlag3", "descEmblem1", "descEmblem2"]
    for t, caption in zip(templates[:5], captions):
        back = t["afmt"]
        assert f'{{{{#{caption}}}}}<div class="meta {NO_LEVEL}">{{{{{caption}}}}}</div>{{{{/{caption}}}}}' in back
        assert back.index(caption) < back.index('<hr id=answer>')


def test_the_place_to_capital_back_names_the_country_under_the_place():
    # A subdivision's back says which country it is in. Only the back, and only where the card has a country.
    from wif_deck.region import build_model

    t = build_model().templates[7]
    assert t["name"] == "place -> capital"
    line = '{{#admin}}<div class="meta">{{admin}}</div>{{/admin}}'
    assert t["afmt"].index("{{FrontSide}}") < t["afmt"].index(line) < t["afmt"].index("<hr id=answer>")
    assert "{{admin}}" not in t["qfmt"]


def test_the_model_id_does_not_move_for_the_level_caption():
    from wif_deck.region import build_model

    assert build_model().model_id == MODEL_ID


# --- the card design of 2026-10-29 ----------------------------------------------------


def _by_name():
    from wif_deck.region import build_model
    return {t["name"]: t for t in build_model().templates}


def test_the_country_is_behind_a_button_on_picture_and_capital_fronts_only():
    """A cue the learner asks for, never on the map card."""
    from wif_deck.region import COUNTRY_HINT

    for name, t in _by_name().items():
        wanted = name.endswith("-> place") and name != "map -> place"
        assert (COUNTRY_HINT in t["qfmt"]) is wanted, name
        # The button hides the country, so the field appears in no front outside it.
        assert "{{admin}}" not in t["qfmt"].replace(COUNTRY_HINT, ""), name
    assert COUNTRY_HINT.startswith("{{#admin}}")          # a sovereign state's card has no button


def test_the_backs_cross_link_the_map_and_the_flag():
    from wif_deck.region import FLAG_XLINK, MAP_XLINK

    templates = _by_name()
    for field in ("flag1", "flag2", "flag3", "emblem1", "emblem2"):
        assert MAP_XLINK in templates[f"{field} -> place"]["afmt"]
    assert FLAG_XLINK in templates["map -> place"]["afmt"]
    assert "{{flag1Full}}" in FLAG_XLINK                  # unmasked, as on the flag's own back


def test_every_back_ends_with_the_sources_and_no_front_shows_them():
    from wif_deck.region import NATIVE_SAME_SCRIPT, SOURCES

    for name, t in _by_name().items():
        # The native-line script follows the sources, as it must follow every line it reads (2026-11-20).
        assert t["afmt"].removesuffix(NATIVE_SAME_SCRIPT).endswith(SOURCES), name
        assert "{{source}}" not in t["qfmt"], name


def test_the_mnemonic_is_on_every_back_and_no_front():
    for name, t in _by_name().items():
        assert "{{mem}}" in t["afmt"], name
        assert "{{mem}}" not in t["qfmt"], name


def test_place_to_flag_is_ord_8_on_flag1_and_shows_it_unmasked():
    from wif_deck.region import build_model

    templates = build_model().templates
    assert templates[8]["name"] == "place -> flag"
    assert templates[8]["qfmt"].startswith("{{#flag1}}") and "{{flag1}}" not in templates[8]["qfmt"]
    assert "{{#flag1Full}}{{flag1Full}}" in templates[8]["afmt"]


def test_night_mode_puts_pictures_on_a_plate_without_moving_their_box():
    """The capital dots are positioned in percentages of the picture's box: a plate made of
    padding or a border would shift every dot."""
    from wif_deck.region import CSS

    for flag in ("nightMode", "night_mode"):
        rule = next(line for line in CSS.splitlines() if line.startswith(f".nightMode img") and flag in line)
        assert "box-shadow" in rule and "padding" not in rule and "border:" not in rule
    # The shadow takes no room, so the plate's width is a margin, or it covers the line above
    # (2026-11-08) - except on a map with capital dots, whose wrapper takes the margin instead.
    assert "box-shadow: 0 0 0 6px" in CSS and "margin: 6px 0;" in CSS
    assert ".nightMode .capmap img, .night_mode .capmap img { margin: 0; }" in CSS
    assert ".nightMode .capmap, .night_mode .capmap { margin-top: calc(0.6em + 6px)" in CSS


def _js_function(script: str, name: str) -> str:
    import re

    return re.search(r"  function " + name + r"\(.*?\n  \}\n", script, re.S).group(0)


def test_a_tap_in_a_speck_mark_answers_the_speck_only_on_its_own_question():
    """A speck's mark is drawn as an ordinary ring: a tap inside a speck's mark is the speck on the speck's own question; on any
    other the land under it answers (Italy under the Vatican's mark), and a drawn mark is highlighted either way, so
    the highlight never tells the own mark from another's. A mark drawn with no stroke (another card's ring holds the
    speck) is the speck's tap area on its own question and nothing on any other. A ring stays below land."""
    import shutil
    import subprocess

    import pytest

    from wif_deck.region import CLICK_BACK_SCRIPT, CLICK_FRONT_SCRIPT

    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    js = _js_function(CLICK_FRONT_SCRIPT, "resolveTap") + r"""
function el(cls, code, stroke) { return { cls: cls, code: code, getAttribute: function (a) {
  return a === 'class' ? this.cls : a === 'data-code' ? this.code : a === 'stroke' ? (stroke || null) : null; } }; }
var mk = el('mk', 'VAT'), picked = el('mk picked', 'VAT'), ita = el('rg', 'ITA'), ring = el('rh', 'SMR');
var held = el('mk', 'VAT', 'none'), plain = { getAttribute: function () { return null; } };
var hkg = el('rh', 'HKG'), chn = el('rh', 'CHN');
function show(r) { return [r.el ? r.el.code : null, r.shown ? r.shown.cls + ':' + r.shown.code : null].join('|'); }
console.log(JSON.stringify([
  show(resolveTap([mk, ita], 'VAT')),            // own question: the speck
  show(resolveTap([picked, ita], 'VAT')),        // a mark an earlier tap picked is still a mark
  show(resolveTap([mk, ita], 'ITA')),            // another question: the land under it
  show(resolveTap([mk, plain], 'SMR')),          // another question, over the sea: nothing
  show(resolveTap([ring, ita], 'SMR')),          // land wins over a ring
  show(resolveTap([ring], 'SMR')),               // a ring alone answers
  show(resolveTap([held, ita], 'VAT')),          // a mark another card's ring holds: still the speck's tap area
  show(resolveTap([held, ita], 'ITA')),          // ... and never shown on another question
  show(resolveTap([hkg, chn], 'HKG')),           // two rings overlap: the asked card's, on its own question
  show(resolveTap([hkg, chn], 'CHN')),           // ... and the other's on the other's question
  show(resolveTap([hkg, chn], 'MAC')),           // ... and the topmost on a third card's question
  show(resolveTap([chn], 'HKG')),                // the other's ring alone: the other card
  show(resolveTap([hkg, chn, ita], 'HKG')),      // land still wins over the asked card's ring
]));
"""
    out = subprocess.run([node, "-e", js], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == ["VAT|mk:VAT", "VAT|mk picked:VAT", "ITA|mk:VAT", "|mk:VAT", "ITA|rg:ITA",
                               "SMR|rh:SMR", "VAT|mk:VAT", "ITA|rg:ITA",
                               "HKG|rh:HKG", "CHN|rh:CHN", "HKG|rh:HKG", "CHN|rh:CHN", "ITA|rg:ITA"]
    # The back judges a marker as it does a ring: inside it only where the tap is on no other card's land, and never
    # the edge a fingertip is measured from.
    assert "!(other && drawnOver(el))" in CLICK_BACK_SCRIPT and "if (drawnOver(targets[i])) continue;" in CLICK_BACK_SCRIPT


def test_a_tap_on_land_highlights_the_whole_card_and_a_ring_or_mark_alone():
    """The front highlights what the back fills: a tap on one island of an archipelago highlights every land element
    with that card's code (Fiji's 41 on its M49 map), never its ring or mark; a tapped ring or mark stays the one
    element, so the highlight never tells the own mark from another's; the next tap clears the whole previous set."""
    import re
    import shutil
    import subprocess

    import pytest

    from wif_deck.region import CLICK_BACK_SCRIPT, CLICK_FRONT_SCRIPT

    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    js = _js_function(CLICK_FRONT_SCRIPT, "pickedSet") + r"""
function el(id, cls, code) { return { id: id, cls: cls, code: code, getAttribute: function (a) {
  return a === 'class' ? this.cls : a === 'data-code' ? this.code : null; } }; }
var map = [el('fj1', 'rg', 'FJI'), el('fj2', 'rg', 'FJI'), el('fj3', '', 'FJI'), el('fjr', 'rh', 'FJI'),
           el('fjm', 'mk', 'FJI'), el('to1', 'rg', 'TON'), el('to2', 'rg picked', 'TON'), el('sea', 'sea', null)];
// The selector the script asks for, matched as a browser would: an exact data-code and each :not(.class) word.
var svg = { querySelectorAll: function (sel) {
  var m = /^\[data-code="([^"]*)"\]((?::not\(\.[\w-]+\))*)$/.exec(sel);
  if (!m) throw new Error('unexpected selector ' + sel);
  var not = (m[2].match(/\.[\w-]+/g) || []).map(function (s) { return s.slice(1); });
  return map.filter(function (e) {
    var words = (e.cls || '').split(/\s+/);
    return e.code === m[1] && not.every(function (n) { return words.indexOf(n) < 0; });
  });
} };
function ids(list) { return list.map(function (e) { return e.id; }); }
console.log(JSON.stringify([
  ids(pickedSet(svg, map[1])),     // one island of Fiji tapped: all its land, no ring, no mark
  ids(pickedSet(svg, map[3])),     // Fiji's ring tapped: the ring alone
  ids(pickedSet(svg, map[4])),     // a speck's mark tapped: the mark alone
  ids(pickedSet(svg, map[5])),     // Tonga: its land, one part still carrying an earlier tap's `picked`
  ids(pickedSet(svg, null)),       // the sea: nothing
]));
"""
    out = subprocess.run([node, "-e", js], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == [["fj1", "fj2", "fj3"], ["fjr"], ["fjm"], ["to1", "to2"], []]
    # The click handler clears the whole previous set before it marks the next, from what resolveTap shows.
    handler = CLICK_FRONT_SCRIPT.split("svg.addEventListener('click'", 1)[1]
    assert re.search(r"picked\.forEach\(function \(e\) \{ e\.classList\.remove\('picked'\); \}\);\s*"
                     r"picked = pickedSet\(svg, got\.shown\);\s*"
                     r"picked\.forEach\(function \(e\) \{ e\.classList\.add\('picked'\); \}\);", handler)
    assert "picked = []" in CLICK_FRONT_SCRIPT
    # The back fills the same card: every element with its code.
    assert "svg.querySelectorAll('[data-code=\"' + code + '\"]')" in CLICK_BACK_SCRIPT


def test_a_region_under_24_px_is_its_whole_land_without_its_ring():
    """"A region under 24 px" is the card's whole drawn land, all its parts together; its ring and mark do not
    count. Measured element by element, rings included, the Ionian Islands (GR-F: islands of about 10 px over 85 px) took the fingertip on the mainland beside them and Hong
    Kong (15 px of land in a 30 px ring) lost it. Each land path here sits in a scaled group, as on a question map."""
    import shutil
    import subprocess

    import pytest

    from wif_deck.region import CLICK_BACK_SCRIPT

    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    js = _js_function(CLICK_BACK_SCRIPT, "drawnOver") + _js_function(CLICK_BACK_SCRIPT, "landSpan") + r"""
function M(a, d, e, f) { return { a: a, d: d, e: e, f: f,
  inverse: function () { return M(1 / this.a, 1 / this.d, -this.e / this.a, -this.f / this.d); },
  multiply: function (n) { return M(this.a * n.a, this.d * n.d, this.a * n.e + this.e, this.d * n.f + this.f); } }; }
var root = M(0.44, 0.44, 8, 100);                       // the root's user units to screen, as on a phone
function svg(tap) { return { getScreenCTM: function () { return root; },
  getAttribute: function (a) { return a === 'data-tap' ? tap : null; },
  createSVGPoint: function () { return { x: 0, y: 0, matrixTransform: function (m) {
    return { x: m.a * this.x + m.e, y: m.d * this.y + m.f }; } }; } }; }
// An element in a scale(0.1) group, its box in the group's units; `px` gives its size on screen at the root's scale.
function el(cls, x, y, w, h) { var g = root.multiply(M(0.1, 0.1, 0, 0)); return {
  getAttribute: function (a) { return a === 'class' ? cls : null; },
  getBBox: function () { return { x: x * 10, y: y * 10, width: w * 10, height: h * 10 }; },
  getScreenCTM: function () { return g; } }; }
var px = 1 / 0.44;                                      // one screen px in root units
function span(s, targets) { return Math.round(landSpan(s, targets) * 0.44 * 10) / 10; }
console.log(JSON.stringify([
  // Three islands of 10 px spread over 85 px: GR-F, not small.
  span(svg('0 0 800 1000'), [el('rg', 100, 100, 10 * px, 10 * px), el('rg', 100 + 37.5 * px, 100 + 20 * px, 10 * px, 10 * px),
                             el('rg', 100 + 75 * px, 100 + 40 * px, 10 * px, 10 * px)]),
  // 15 px of land in a 30 px ring: HKG, small.
  span(svg('0 0 800 1000'), [el('rg', 200, 200, 15 * px, 12 * px), el('rh', 200 - 7.5 * px, 200 - 9 * px, 30 * px, 30 * px)]),
  // One 10 px card: small.
  span(svg('0 0 800 1000'), [el('rg', 300, 300, 10 * px, 8 * px)]),
  // A speck's mark does not count either.
  span(svg('0 0 800 1000'), [el('rg', 300, 300, 2 * px, 2 * px), el('mk', 290, 290, 26 * px, 26 * px)]),
  // Land outside the tap area (a tile's edge) is not drawn there: only the part inside counts.
  span(svg('0 0 400 400'), [el('rg', 390, 100, 10 * px, 2 * px), el('rg', 500, 100, 40 * px, 10 * px)]),
]));
"""
    out = subprocess.run([node, "-e", js], capture_output=True, text=True, check=True).stdout
    ionian, hong_kong, single, speck, cut = json.loads(out)
    assert ionian == 85 and ionian >= 24                   # not small: no fingertip on the mainland beside it
    assert hong_kong == 15 and hong_kong < 24              # small though its ring is 30 px
    assert single == 10 and single < 24
    assert speck == 2
    assert cut == 4.4                                      # 10 root units inside the tap area, the far part dropped
    # The back's small test is this measure, and a fingertip is still measured from the land alone.
    assert "landSpan(svg, targets) * t.scale < SMALL_PX" in CLICK_BACK_SCRIPT
    assert "if (drawnOver(targets[i])) continue;" in CLICK_BACK_SCRIPT


def test_a_fingertip_is_measured_with_round_joins():
    """Found 2026-11-19 on the Southern Europe question map: the back measured a fingertip by stroking the card's hit
    path at twice the tolerance with the default miter join, so a sliver's sharp corner (the Vatican's 0.3 px moved-land
    path) reached past 12 px and a tap on San Marino's mark, 16 px away, was judged a hit. Round joins and caps make
    the stroke exactly the tolerance round the path."""
    from wif_deck.region import CLICK_BACK_SCRIPT

    body = CLICK_BACK_SCRIPT.split("function nearBorder", 1)[1].split("function", 1)[0]
    assert "stroke-linejoin:round" in body and "stroke-linecap:round" in body


def test_click_scripts_hold_no_field_reference():
    """Anki fills every `{{...}}` in a template, inside a script too: a field name written in a script's comment
    would paste that field's HTML into the script (found 2026-11-20, a `{{map}}` in a comment on the front)."""
    import re

    from wif_deck.region import CLICK_BACK_SCRIPT, CLICK_FRONT_SCRIPT

    for script in (CLICK_FRONT_SCRIPT, CLICK_BACK_SCRIPT):
        assert not re.findall(r"\{\{[^}]*\}\}", script)


def test_a_native_line_spelled_like_the_english_is_hidden_by_script():
    # Every native line carries its English name, and the script that
    # compares them follows every side that prints one; no field is written into the script.
    from wif_deck.region import NATIVE_SAME_SCRIPT

    for template in _templates():
        for side in ("qfmt", "afmt"):
            html = template[side]
            assert 'class="native">' not in html
            if 'class="native"' in html:
                assert html.endswith(NATIVE_SAME_SCRIPT)
    assert "{{" not in NATIVE_SAME_SCRIPT


# --- the internet domain cards of 2026-12-05 -------------------------------------------------------------------------


def test_the_domain_cards_are_ords_12_and_13_on_cctld_both_ways():
    from wif_deck.region import MAP_XLINK, NATIVE_SAME_SCRIPT, PLACE_NAMED, build_model

    templates = build_model().templates
    asks_place, asks_domain = templates[12], templates[13]
    assert (asks_place["name"], asks_domain["name"]) == ("domain -> place", "place -> domain")
    for t in (asks_place, asks_domain):
        assert t["qfmt"].startswith("{{#ccTld}}") and t["qfmt"].removesuffix(NATIVE_SAME_SCRIPT).endswith("{{/ccTld}}")
    # The domain asks for the place, whose name is only on the back, with the map under it.
    assert "{{ccTld}}" in asks_place["qfmt"] and "{{placeEng}}" not in asks_place["qfmt"]
    assert MAP_XLINK in asks_place["afmt"]
    # The place asks for the domain, which is only on the back - the fold too names it, so it is a back only.
    assert PLACE_NAMED in asks_domain["qfmt"] and "{{ccTld}}" not in asks_domain["qfmt"]
    assert asks_domain["afmt"].index("<hr id=answer>") < asks_domain["afmt"].index('<div class="domain">{{ccTld}}</div>')
    # Its back leaves out the place's note, which is about the place, not its domain (2026-12-06).
    assert "{{note}}" not in asks_domain["afmt"] and "{{note}}" in asks_place["afmt"]


def test_the_currency_card_is_ord_14_on_currency_one_way():
    from wif_deck.region import NATIVE_SAME_SCRIPT, PLACE_NAMED, build_model

    t = build_model().templates[14]
    assert t["name"] == "place -> currency"
    assert t["qfmt"].startswith("{{#currency}}") and t["qfmt"].removesuffix(NATIVE_SAME_SCRIPT).endswith("{{/currency}}")
    assert PLACE_NAMED in t["qfmt"] and "{{currency}}" not in t["qfmt"]
    assert t["afmt"].index("<hr id=answer>") < t["afmt"].index('<div class="currency">')
    # Like `place -> domain`, no note: it is about the place, not its currency (2026-12-06).
    assert "{{note}}" not in t["afmt"]
    # One way only: no card asks with the currency.
    assert not any("{{currency}}" in x["qfmt"] for x in build_model().templates)


def test_the_currency_recordings_play_only_in_the_answer_line_of_the_currency_card():
    from wif_deck.region import CURRENCY_ANSWER, FIELD_NAMES, build_model

    assert FIELD_NAMES[62] == "currencyAudio"                        # appended as field 63: no field moves
    for t in build_model().templates:
        assert "currencyAudio" not in t["qfmt"], t["name"]
        assert ("currencyAudio" in t["afmt"]) is (t["name"] == "place -> currency"), t["name"]
    back = build_model().templates[14]["afmt"]
    assert '<div class="currency">' + CURRENCY_ANSWER + "</div>" in back
    # The answer line where a currency is recorded, else the plain cell: never both, never neither (2026-12-06).
    assert CURRENCY_ANSWER == ("{{#currencyAudio}}{{currencyAudio}}{{/currencyAudio}}"
                               "{{^currencyAudio}}{{currency}}{{/currencyAudio}}")
    fold = back.split('<details class="more">', 1)[1]
    assert "currencyAudio" not in fold                              # never where autoplay would play it on every back


# --- the calling code cards of 2026-12-06 ----------------------------------------------------------------------------


def test_the_calling_code_cards_are_ords_15_and_16_both_ways():
    from wif_deck.region import FIELD_NAMES, MAP_XLINK, NATIVE_SAME_SCRIPT, PLACE_NAMED, build_model

    assert FIELD_NAMES[63] == "callingCodeShared"                    # appended as field 64: no field moves
    templates = build_model().templates
    assert len(templates) == 17
    asks_place, asks_code = templates[15], templates[16]
    assert (asks_place["name"], asks_code["name"]) == ("calling code -> place", "place -> calling code")
    for t in (asks_place, asks_code):
        assert t["qfmt"].startswith("{{#callingCode}}")
        assert t["qfmt"].removesuffix(NATIVE_SAME_SCRIPT).endswith("{{/callingCode}}")
    # The code asks for the place, the map under the answer, and names every other place of a shared code.
    assert "{{callingCode}}" in asks_place["qfmt"] and "{{placeEng}}" not in asks_place["qfmt"]
    assert MAP_XLINK in asks_place["afmt"]
    shared = '{{#callingCodeShared}}<div class="meta">Also: {{callingCodeShared}}</div>{{/callingCodeShared}}'
    assert asks_place["afmt"].index("<hr id=answer>") < asks_place["afmt"].index(shared)
    # The shared places are only ever on that back: never on a front, and nowhere else.
    for t in templates:
        assert "callingCodeShared" not in t["qfmt"], t["name"]
        assert ("callingCodeShared" in t["afmt"]) is (t is asks_place), t["name"]
    # The place asks for the code, only on its back; like `place -> domain`, no note (2026-12-06).
    assert PLACE_NAMED in asks_code["qfmt"] and "{{callingCode}}" not in asks_code["qfmt"]
    assert asks_code["afmt"].index("<hr id=answer>") < asks_code["afmt"].index('<div class="callcode">{{callingCode}}</div>')
    assert "{{note}}" not in asks_code["afmt"] and "{{note}}" in asks_place["afmt"]


# --- the currency's name origin of 2026-12-17 ------------------------------------------------------------------------


def test_the_currency_origin_is_field_65_under_the_currency_answer_and_the_folds_currency_line_only():
    from wif_deck.region import CURRENCY_ANSWER, CURRENCY_ORIGIN, FIELD_NAMES, build_model

    assert FIELD_NAMES[64] == "currencyOrigin" and len(FIELD_NAMES) == 65   # appended as field 65: no field moves
    assert CURRENCY_ORIGIN == '{{#currencyOrigin}}<div class="corigin">{{currencyOrigin}}</div>{{/currencyOrigin}}'
    fold_line = ('{{#currency}}<div class="mfact">Currency: {{currency}}</div>'
                 '{{#currencyOrigin}}<div class="mfact corigin">{{currencyOrigin}}</div>{{/currencyOrigin}}{{/currency}}')
    for t in build_model().templates:
        assert "currencyOrigin" not in t["qfmt"], t["name"]           # never on a front: it would give the answer
        before, fold = (t["afmt"].split('<details class="more">', 1) + [""])[:2]
        if fold:
            assert fold.count("{{currencyOrigin}}") == 1 and fold_line in fold, t["name"]
        # Outside the fold only the currency card's answer shows it, never inside `mem` or `note`.
        assert before.count("{{currencyOrigin}}") == (t["name"] == "place -> currency"), t["name"]
        for section in ("mem", "note"):
            for part in re.findall(r"\{\{#%s\}\}.*?\{\{/%s\}\}" % (section, section), t["afmt"], flags=re.S):
                assert "currencyOrigin" not in part, t["name"]
    back = build_model().templates[14]["afmt"]
    answer = '<div class="currency">' + CURRENCY_ANSWER + "</div>"
    assert back.index("<hr id=answer>") < back.index(answer) < back.index(CURRENCY_ORIGIN) < back.index("{{#mem}}")
