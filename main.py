"""
Anki Deck Generator from JSON

This script converts JSON files (typically from LLM outputs) into Anki deck packages (.apkg).
It supports subdeck hierarchies, automatically cleans markdown code blocks,
and generates dynamic output filenames based on input.
"""

import json
import sys
from pathlib import Path  
from typing import Dict, List
import genanki
import random
import re


class CardModel:
    """Responsible for defining the Anki card template (Single Responsibility)."""
    
    @staticmethod
    def get_basic_model() -> genanki.Model:
        """Returns a basic front/back Anki card model."""
        return genanki.Model(
            1607392319,
            'Simple Model',
            fields=[
                {'name': 'Question'},
                {'name': 'Answer'},
            ],
            templates=[
                {
                    'name': 'Card 1',
                    'qfmt': '{{Question}}',
                    'afmt': '{{FrontSide}}<hr id="answer">{{Answer}}',
                },
            ]
        )


class JsonCleaner:
    """Handles JSON string cleaning operations (Single Responsibility)."""
    
    @staticmethod
    def clean_markdown_codeblock(json_str: str) -> str:
        """Removes markdown code blocks if present (e.g., ```json ... ```)."""
        pattern = r"^```json\s*(.*?)\s*```$"
        match = re.search(pattern, json_str, re.DOTALL)
        return match.group(1) if match else json_str


class DeckPathResolver:
    """Resolves deck paths and handles subdeck hierarchy (Single Responsibility)."""
    
    @staticmethod
    def resolve_full_path(main_deck: str, subdeck: str) -> str:
        """
        Resolves the full deck path including subdecks.
        Example: main="Biology", subdeck="Cell" -> "Biology::Cell"
        """
        if not subdeck:
            return main_deck
        
        if subdeck.startswith(f"{main_deck}::"):
            return subdeck
        
        return f"{main_deck}::{subdeck}"


class DeckManager:
    """Manages deck creation and card assignment (Single Responsibility)."""
    
    def __init__(self, model: genanki.Model):
        self.model = model
        self.decks: Dict[str, genanki.Deck] = {}
    
    def get_or_create_deck(self, deck_name: str) -> genanki.Deck:
        """Gets an existing deck or creates a new one if it doesn't exist."""
        if deck_name not in self.decks:
            deck_id = random.randrange(1 << 30, 1 << 31)
            self.decks[deck_name] = genanki.Deck(deck_id, deck_name)
        return self.decks[deck_name]
    
    def add_card(self, deck_name: str, front: str, back: str, tags: List[str]) -> None:
        """Adds a card to the specified deck."""
        deck = self.get_or_create_deck(deck_name)
        note = genanki.Note(
            model=self.model,
            fields=[front, back],
            tags=tags
        )
        deck.add_note(note)
    
    def get_all_decks(self) -> List[genanki.Deck]:
        """Returns all created decks."""
        return list(self.decks.values())


class AnkiDeckGenerator:
    """
    Main orchestrator for converting JSON to Anki decks.
    Follows Open/Closed Principle - extensible for new features without modification.
    """
    
    def __init__(self):
        self.json_cleaner = JsonCleaner()
        self.path_resolver = DeckPathResolver()
        self.model = CardModel.get_basic_model()
        self.deck_manager = DeckManager(self.model)
    
    def load_json(self, file_path: str) -> dict:
        """Loads and parses JSON from file, cleaning markdown blocks if needed."""
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_content = f.read()
        
        cleaned_content = self.json_cleaner.clean_markdown_codeblock(raw_content)
        return json.loads(cleaned_content)
    
    def process_cards(self, data: dict) -> None:
        """Processes all cards from the JSON data."""
        main_deck_name = data.get("deck_name", "Exported Deck")
        cards = data.get("cards", [])
        
        print(f"Processing '{main_deck_name}' with {len(cards)} cards...")
        
        for card in cards:
            full_deck_name = self.path_resolver.resolve_full_path(
                main_deck_name,
                card.get("subdeck", "")
            )
            
            self.deck_manager.add_card(
                deck_name=full_deck_name,
                front=card.get("front", ""),
                back=card.get("back", ""),
                tags=card.get("tags", [])
            )
    
    def export_package(self, output_path: str) -> None:
        """Exports all decks to an Anki package file."""
        package = genanki.Package(self.deck_manager.get_all_decks())
        package.write_to_file(output_path)
        print(f"Success! File created: {output_path}")
    
    def generate(self, json_file: str, output_file: str = "anki_deck.apkg") -> None:
        """Main method to generate Anki deck from JSON file."""
        try:
            data = self.load_json(json_file)
            self.process_cards(data)
            self.export_package(output_file)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON format in file.")
            print(f"Details: {e}")
            sys.exit(1)
        except FileNotFoundError:
            print(f"Error: File '{json_file}' not found.")
            sys.exit(1)
        except Exception as e:
            print(f"Unexpected error occurred: {e}")
            sys.exit(1)


def main():
    input_arg = sys.argv[1] if len(sys.argv) > 1 else "cards.json"
    input_path = Path(input_arg)
    
    # 3. Generate output name: "filename" -> "filename_deck.apkg"
    # .stem returns file name without file type
    output_filename = f"{input_path.stem}_deck.apkg"
    generator = AnkiDeckGenerator()

    # convert input_path back to string for open() compatibility
    generator.generate(str(input_path), output_filename)


if __name__ == "__main__":
    main()
