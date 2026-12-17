"""The writer's identity rules and byte stability, read from the .apkg's SQLite collection with the standard library.

Nothing here launches or contacts Anki.
"""

import hashlib
import json
import sqlite3
import zipfile

import pytest

from wif_deck import (DEFAULT_DECK_ID, DEFAULT_DECK_NAME, PARENT_DECK_ID, PARENT_DECK_NAME, Deck, Note, NoteType,
                      deck_id_for, write_package)
from wif_deck.markup import FINGERTIP_PX, map_field
from wif_deck.region import CLICK_BACK_SCRIPT, FIELD_NAMES, MODEL_ID, MODEL_NAME, REGION, build_model

TINY = NoteType(model_id=1600000001, name="Tiny", fields=("Front", "Back"),
                templates=({"name": "card", "qfmt": "{{Front}}", "afmt": "{{Back}}"},), css="")
REGIONS = Deck(DEFAULT_DECK_ID, DEFAULT_DECK_NAME, "<p>pointer</p>")
TOP = Deck(PARENT_DECK_ID, PARENT_DECK_NAME, "<p>sources</p>")


def region_note(guid: str, **values: str) -> Note:
    return Note(guid=guid, fields=[values.get(f, "") for f in FIELD_NAMES], tags=["WiF::test"], note_type=REGION,
                deck=REGIONS)


def collection(apkg, sql):
    with zipfile.ZipFile(apkg) as z:
        db = apkg.parent / (apkg.name + ".anki2")
        db.write_bytes(z.read("collection.anki2"))
    with sqlite3.connect(db) as con:
        return con.execute(sql).fetchall()


# --- pinned identity: never change these -----------------------------------------------------------------------


def test_the_pinned_ids_and_names():
    assert MODEL_ID == 1734829105 and MODEL_NAME == "Region (World in Flashcards)"
    assert (DEFAULT_DECK_ID, DEFAULT_DECK_NAME) == (1734829106, "World in Flashcards::Regions")
    assert (PARENT_DECK_ID, PARENT_DECK_NAME) == (1588074229, "World in Flashcards")
    assert deck_id_for(DEFAULT_DECK_NAME) == DEFAULT_DECK_ID and deck_id_for(PARENT_DECK_NAME) == PARENT_DECK_ID
    assert deck_id_for("T::Test") == deck_id_for("T::Test") != deck_id_for("T::Other")
    assert (1 << 30) <= deck_id_for("T::Test") < (1 << 31)


def test_the_region_fields_are_appended_never_inserted():
    # Anki stores a note's values as a positional list: this list may only grow at its end.
    assert FIELD_NAMES == [
        "placeEng", "placeOri", "capitalEng", "capitalOri", "placeIPA", "capitalIPA",
        "descFlag1", "descFlag2", "descFlag3", "descFlag4", "descFlag5", "flag1", "flag2", "flag3", "flag4", "flag5",
        "descEmblem1", "descEmblem2", "emblem1", "emblem2", "map", "note", "language", "category", "admin", "mem",
        "source", "status",
        "flag1Full", "flag2Full", "flag3Full", "flag4Full", "flag5Full", "emblem1Full", "emblem2Full",
        "otherLanguages",
        "iso3166_1Alpha2", "iso3166_1Alpha3", "iso3166_1Numeric", "iso3166_2", "currency", "callingCode", "ccTld",
        "capitalCoord", "capitalDot", "placeAudio", "capitalAudio", "placeEngAudio", "capitalEngAudio",
        "questionMap", "mapCredit", "descCapital", "wifKey", "regionCode", "area",
        "flagMeaning1", "flagMeaning2", "flagMeaning3", "flagMeaning4", "flagMeaning5", "emblemMeaning1", "emblemMeaning2",
        "currencyAudio", "callingCodeShared", "currencyOrigin",
    ]
    assert [f["name"] for f in build_model().fields] == FIELD_NAMES


def test_the_region_cards_in_their_ord_order():
    names = [t["name"] for t in build_model().templates]
    assert names == ["flag1 -> place", "flag2 -> place", "flag3 -> place", "emblem1 -> place", "emblem2 -> place",
                     "map -> place", "capital -> place", "place -> capital", "place -> flag", "place -> map",
                     "flag4 -> place", "flag5 -> place", "domain -> place", "place -> domain",
                     "place -> currency", "calling code -> place", "place -> calling code"]


# --- the writer ---------------------------------------------------------------------------------------------------


def test_identical_input_gives_identical_bytes(tmp_path):
    notes = [region_note("g1", placeEng="Finland", map=map_field("FIN-m.svg")), region_note("g2", placeEng="Norway")]
    a, b = tmp_path / "a.apkg", tmp_path / "b.apkg"
    write_package(notes, a, decks=[TOP, REGIONS], timestamp=1763800000)
    write_package(notes, b, decks=[TOP, REGIONS], timestamp=1763800000)
    assert hashlib.sha256(a.read_bytes()).digest() == hashlib.sha256(b.read_bytes()).digest()


def test_the_timestamp_reaches_the_note_type_and_the_notes(tmp_path):
    apkg = write_package([region_note("g1", placeEng="Finland")], tmp_path / "d.apkg", timestamp=1763800000)
    assert {m for (m,) in collection(apkg, "select mod from notes")} == {1763800000}
    models = json.loads(collection(apkg, "select models from col")[0][0])
    assert models[str(MODEL_ID)]["mod"] == 1763800000


def test_guids_tags_and_due_are_written_as_given(tmp_path):
    notes = [region_note("guid-a", placeEng="A", map="a"), region_note("guid-b", placeEng="B", map="b")]
    notes[0].due, notes[1].due = 2, 1
    apkg = write_package(notes, tmp_path / "d.apkg")
    assert sorted(g for (g,) in collection(apkg, "select guid from notes")) == ["guid-a", "guid-b"]
    assert {t.strip() for (t,) in collection(apkg, "select tags from notes")} == {"WiF::test"}
    due = dict(collection(apkg, "select n.guid, c.due from cards c join notes n on n.id = c.nid"))
    assert due == {"guid-a": 2, "guid-b": 1}


def test_a_card_only_where_its_source_field_is_filled(tmp_path):
    apkg = write_package([region_note("g", placeEng="Finland", map="<img src=\"FIN-m.png\">")], tmp_path / "d.apkg")
    assert collection(apkg, "select ord from cards") == [(5,)]            # map -> place alone


def test_decks_in_the_order_given_and_each_note_in_its_own(tmp_path):
    other = Deck(deck_id_for("T::Other"), "T::Other")
    notes = [region_note("g1", placeEng="A", map="m"), Note("g2", ["front", "back"], [], TINY, other)]
    apkg = write_package(notes, tmp_path / "d.apkg", decks=[TOP, REGIONS])
    decks = {d["name"]: d for d in json.loads(collection(apkg, "select decks from col")[0][0]).values()}
    assert decks[PARENT_DECK_NAME]["desc"] == "<p>sources</p>" and decks[DEFAULT_DECK_NAME]["desc"] == "<p>pointer</p>"
    assert decks["T::Other"]["id"] == other.deck_id
    by_guid = dict(collection(apkg, "select n.guid, c.did from cards c join notes n on n.id = c.nid"))
    assert by_guid == {"g1": DEFAULT_DECK_ID, "g2": other.deck_id}
    models = json.loads(collection(apkg, "select models from col")[0][0])
    assert set(models) == {str(MODEL_ID), str(TINY.model_id)}


def test_only_the_media_named_is_packaged(tmp_path):
    (tmp_path / "FIN-m.png").write_bytes(b"\x89PNG")
    (tmp_path / "stale.png").write_bytes(b"\x89PNG")
    apkg = write_package([region_note("g", map="x")], tmp_path / "d.apkg", media_paths=[tmp_path / "FIN-m.png"])
    with zipfile.ZipFile(apkg) as z:
        assert list(json.loads(z.read("media")).values()) == ["FIN-m.png"]


def test_refusals_before_anything_is_written(tmp_path):
    out = tmp_path / "d.apkg"
    with pytest.raises(FileNotFoundError):
        write_package([region_note("g", map="x")], out, media_paths=[tmp_path / "missing.png"])
    with pytest.raises(ValueError, match="note type's fields"):
        write_package([Note("g", ["only one"], [], TINY, REGIONS)], out)
    with pytest.raises(ValueError, match="names two decks"):
        write_package([region_note("g")], out, decks=[TOP, Deck(PARENT_DECK_ID, "Another name")])
    assert not out.exists()


def test_the_back_judges_with_the_markup_fingertip():
    assert f"var TOL_PX = {FINGERTIP_PX}, SMALL_PX = 2 * TOL_PX;" in CLICK_BACK_SCRIPT


def test_a_map_field_stacks_its_pictures_in_one_wrapper():
    assert map_field("NGA-b1.svg", "NG-LA-o.svg") == ('<span class="wifmap"><img src="NGA-b1.svg">'
                                                      '<img src="NG-LA-o.svg"></span>')
    with pytest.raises(ValueError):
        map_field()
