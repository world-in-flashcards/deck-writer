"""The World in Flashcards note types and Anki ``.apkg`` writer.

``wif_deck.region`` holds the Region note type, ``wif_deck.markup`` the markup its fields carry, and
``wif_deck.package`` the notes, decks and the writer.
"""

from .package import (DEFAULT_DECK_ID, DEFAULT_DECK_NAME, FIXED_TIMESTAMP, PARENT_DECK_ID, PARENT_DECK_NAME, Deck,
                      Note, NoteType, deck_id_for, write_package)

__version__ = "0.4.0"

__all__ = ["DEFAULT_DECK_ID", "DEFAULT_DECK_NAME", "FIXED_TIMESTAMP", "PARENT_DECK_ID", "PARENT_DECK_NAME", "Deck",
           "Note", "NoteType", "deck_id_for", "write_package"]
