"""Notes, note types and decks, written as one reproducible ``.apkg``.

Knows nothing about geography: a note arrives finished - its GUID, its field values in its note type's order, its
tags - and is written as given. Identity rules, in the order they matter:

1. A note type's model id and a deck's id never change once a deck has been generated from them: a new id makes a
   second note type or deck in a learner's collection instead of updating the first.
2. A note's GUID is supplied by the caller, who keeps it stable; it is never derived here.
3. The same notes, media and timestamp give a byte-identical file.
"""

from __future__ import annotations

import hashlib
import shutil
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

import genanki

# Fixed epoch for the collection so repeated runs are reproducible instead of timestamped: 2020-01-01T00:00:00Z.
# Only the default: a caller that wants Anki to import its changes passes a newer timestamp, since Anki updates an
# existing note type or note only from a newer file.
FIXED_TIMESTAMP = 1577836800
ZIP_DATE_TIME = (2020, 1, 1, 0, 0, 0)

# --- the World in Flashcards decks: never change these --------------------------------------------------------------

# The top-level deck every set sits under, packaged as a deck of its own so it can carry the description.
PARENT_DECK_NAME = "World in Flashcards"
PARENT_DECK_ID = 1588074229
# The regions' subdeck. A deck's name is frozen once the deck is public: a renamed deck under the same id updates the
# notes, but Anki leaves their cards in the old deck and creates the new name empty.
DEFAULT_DECK_NAME = "World in Flashcards::Regions"
DEFAULT_DECK_ID = 1734829106


def deck_id_for(name: str) -> int:
    """Stable id from the deck name; the default name and its parent keep their pinned constants."""
    if name == DEFAULT_DECK_NAME:
        return DEFAULT_DECK_ID
    if name == PARENT_DECK_NAME:
        return PARENT_DECK_ID
    digest = hashlib.sha256(name.encode("utf-8")).digest()
    # genanki ids are conventionally in [1<<30, 1<<31).
    return (1 << 30) + int.from_bytes(digest[:4], "big") % (1 << 30)


@dataclass(frozen=True)
class NoteType:
    """A note type: its pinned model id, name, fields in order, card templates (``name``, ``qfmt``, ``afmt``) and CSS."""

    model_id: int
    name: str
    fields: tuple[str, ...]
    templates: tuple[dict[str, str], ...] = field(hash=False)
    css: str = field(default="", hash=False)

    def model(self) -> genanki.Model:
        """A fresh genanki model of this note type."""
        return genanki.Model(
            model_id=self.model_id,
            name=self.name,
            fields=[{"name": name} for name in self.fields],
            templates=[dict(t) for t in self.templates],
            css=self.css,
        )


@dataclass(frozen=True)
class Deck:
    """A deck by its pinned id and name, and the description Anki shows for it."""

    deck_id: int
    name: str
    description: str = ""


@dataclass
class Note:
    """One finished note: its GUID, its field values in its note type's order, its tags, its note type and deck, and
    its new-card position (``due``; ``None`` leaves genanki's default)."""

    guid: str
    fields: Sequence[str]
    tags: Sequence[str]
    note_type: NoteType
    deck: Deck
    due: int | None = None


def write_package(
    notes: Iterable[Note],
    out_path: Path,
    decks: Sequence[Deck] = (),
    media_paths: Iterable[Path | str] = (),
    timestamp: int = FIXED_TIMESTAMP,
) -> Path:
    """Write one ``.apkg``: every deck in ``decks``, in that order, then any deck a note names that ``decks`` does
    not; each note in the order given, in its own deck. ``media_paths`` is the explicit list of files the notes
    reference - never a whole cache directory, so a stale file cannot stow away in the deliverable.

    A note whose values do not match its note type's fields, a deck id named twice under different names, and a
    media file not on disk are refused before anything is written."""
    notes = list(notes)
    order: list[Deck] = list(decks)
    for note in notes:
        if note.deck not in order:
            order.append(note.deck)
    names: dict[int, str] = {}
    for d in order:
        if names.setdefault(d.deck_id, d.name) != d.name:
            raise ValueError(f"deck id {d.deck_id} names two decks: {names[d.deck_id]!r} and {d.name!r}")
    bad = [n.guid for n in notes if len(n.fields) != len(n.note_type.fields)]
    if bad:
        raise ValueError(f"{len(bad)} notes do not match their note type's fields, e.g. {bad[:5]}")

    built = {d: genanki.Deck(d.deck_id, d.name, description=d.description) for d in order}
    models: dict[NoteType, genanki.Model] = {}
    for note in notes:
        model = models.get(note.note_type)
        if model is None:
            model = models[note.note_type] = note.note_type.model()
        kwargs = {"due": note.due} if note.due is not None else {}
        built[note.deck].add_note(genanki.Note(model=model, fields=list(note.fields), guid=note.guid,
                                               tags=list(note.tags), **kwargs))

    media = sorted(set(map(Path, media_paths)))
    missing = [str(p) for p in media if not p.exists()]
    if missing:
        raise FileNotFoundError(f"media referenced by notes but not on disk: {missing}")

    package = genanki.Package([built[d] for d in order], media_files=[str(p) for p in media])
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    package.write_to_file(str(out_path), timestamp=timestamp)
    normalise_zip(out_path)
    return out_path


def normalise_zip(path: Path) -> None:
    """Repack with sorted entries and a fixed date, so identical input gives identical bytes rather than merely
    identical content."""
    with zipfile.ZipFile(path) as src:
        entries = sorted(src.namelist())
        payloads = {name: src.read(name) for name in entries}

    tmp = path.with_suffix(path.suffix + ".tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        for name in entries:
            info = zipfile.ZipInfo(name, date_time=ZIP_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            dst.writestr(info, payloads[name])
    shutil.move(str(tmp), str(path))
