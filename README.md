# deck-writer

The note type and Anki package writer behind **World in Flashcards**, a collection of geography flashcards: every
country, territory and first-level subdivision, with its map, flag, emblem, capital, native name and pronunciation.

This package takes finished notes (GUID, fields, tags) and their media files, and writes an Anki `.apkg` with
stable model, deck and note IDs, so re-importing a newer deck updates your notes in place rather than duplicating them.

It is used by the World in Flashcards website's export and by the generator that builds the decks.

## What is in it

- `wif_deck.package`: the writer. `Note`, `NoteType` and `Deck`, `write_package()`, and the pinned World in
  Flashcards deck ids. The same notes, media and timestamp always give a byte-identical file. It knows nothing about
  geography.
- `wif_deck.region`: the `Region (World in Flashcards)` note type. Its 55 fields, card templates, CSS and click-card
  scripts, under the pinned model id.
- `wif_deck.markup`: the markup the templates expect in a field (the stacked map, the capital dot's class, the
  caption's level label, the click card's fingertip), so a field is written to match its template.

The model and deck ids never change. Fields are only ever appended, because Anki stores a note's values as a
positional list.

## Use

Requires Python 3.13 or newer. It depends on `genanki` 0.13.1, pinned.

```python
from pathlib import Path

from wif_deck import DEFAULT_DECK_ID, DEFAULT_DECK_NAME, Deck, Note, write_package
from wif_deck.markup import map_field
from wif_deck.region import FIELD_NAMES, REGION

values = {"placeEng": "Finland", "map": map_field("FIN-m.svg")}
note = Note(guid="...", fields=[values.get(f, "") for f in FIELD_NAMES], tags=["WiF::level::country-or-territory"],
            note_type=REGION, deck=Deck(DEFAULT_DECK_ID, DEFAULT_DECK_NAME))
write_package([note], Path("deck.apkg"), media_paths=[Path("FIN-m.svg")])
```

A card is generated only where its source field is filled, so a note with just `placeEng` and `map` gives one card.

## Development

```
uv sync
uv run python -m pytest
```

The click-card tests run the template scripts under Node where it is installed, and are skipped otherwise. Nothing
here launches or contacts Anki.

## Licence

The code is MIT-licensed. The flashcard content it packages (maps, flags, emblems, recordings, text) carries its own
terms, credited per note in its `source` field; some of it is for non-commercial use only.
