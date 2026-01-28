# Anki Deck Generator

A Python tool that converts JSON files into Anki deck packages (.apkg). Designed to work seamlessly with LLM-generated flashcard content, supporting subdeck hierarchies and automatic formatting cleanup.

## Features

- 🎴 **JSON to Anki**: Converts structured JSON into ready-to-import Anki decks
- 🌳 **Subdeck Support**: Automatically creates hierarchical deck structures
- 🤖 **LLM-Friendly**: Strips markdown code blocks (```json```) automatically
- 🏷️ **Tag Support**: Preserves tags for better card organization
- 📦 **Smart Naming**: Automatically generates output filenames based on input (e.g., `biology.json` → `biology_deck.apkg`)
- 🎯 **Simple Import**: Double-click the .apkg file to import into Anki

## Installation

### Prerequisites

- Python 3.7 or higher
- Anki installed on your system

### Setup

1. Clone this repository:
```bash
git clone <repository-url>
cd ankiGenerator
```

2. Install required dependencies:
```bash
pip install genanki
```

## Usage

### Basic Usage

1. Create a JSON file with your flashcards (see format below)
2. Run the script:

```bash
python main.py cards.json
```

3. Import the generated `cards_deck.apkg` file into Anki by double-clicking it

### Custom Input Files

```bash
python main.py my_custom_input.json
```

The output file is automatically named based on your input file. For example:
- `anatomy_cards.json` → `anatomy_cards_deck.apkg`
- `biology.json` → `biology_deck.apkg`
- `flashcards.json` → `flashcards_deck.apkg`

## JSON Format

The script expects JSON in the following format:

```json
{
  "deck_name": "Biology",
  "cards": [
    {
      "front": "What is the powerhouse of the cell?",
      "back": "Mitochondria",
      "tags": ["biology", "cell"],
      "subdeck": ""
    },
    {
      "front": "What is the function of ribosomes?",
      "back": "Protein synthesis",
      "tags": ["biology", "cell", "protein"],
      "subdeck": "Cell Structure"
    }
  ]
}
```

### Field Descriptions

- **deck_name**: Main deck name (defaults to "Exported Deck" if not provided)
- **cards**: Array of flashcard objects
  - **front**: Question/front side of the card
  - **back**: Answer/back side of the card
  - **tags**: Array of tags (optional, defaults to empty array)
  - **subdeck**: Subdeck path (optional, leave empty for main deck)

### Subdeck Hierarchy

The subdeck field creates nested decks in Anki:

- Empty subdeck → Card goes to main deck: `Biology`
- `"subdeck": "Cell Structure"` → Creates: `Biology::Cell Structure`
- `"subdeck": "Cell Structure::Organelles"` → Creates: `Biology::Cell Structure::Organelles`

## Architecture

The codebase follows SOLID principles for maintainability:

- **CardModel**: Defines Anki card templates
- **JsonCleaner**: Handles JSON preprocessing
- **DeckPathResolver**: Manages deck hierarchy logic
- **DeckManager**: Creates and manages deck objects
- **AnkiDeckGenerator**: Orchestrates the conversion process

## Example Workflow

### 1. Generate JSON with an LLM

Use a prompt like:
```
You are an expert at creating high-quality Anki flashcards from educational content such as Wikipedia articles or textbooks or lecture slides.

Your goal is to analyze the provided content and produce **clear, structured, and language-consistent flashcards**.

---

### 🌍 LANGUAGE
- The language of the output (questions, answers, tags, subdeck names) **must always match the input language**.
- If the content is in German, all output must be in **German**.

---

### 📦 OUTPUT FORMAT
Return your response **only** as a valid JSON object in this exact structure:

```json
{
  "deck_name": "Main Deck Name",
  "cards": [
    {
      "front": "Question text",
      "back": "Answer text",
      "tags": ["tag1", "tag2"],
      "subdeck": "Optional::Subdeck::Path"
    }
  ]
}

- Each card must have a `"front"` and `"back"` text.
- `"tags"` is always a list of lowercase single-word strings without spaces (use `_` or `-` instead of spaces).
  ✅ Example: `["zellmembran", "lipiddoppelschicht", "biologie"]`
  🚫 Not allowed: `["Articulatio femoropatellaris"]` (contains a space!)
- `"subdeck"` should represent the section hierarchy of the original text (use `::` for nesting).

---

### 🧩 RULES FOR CARD CREATION
1. Create **clear, focused, and factual** questions.
2. Each card covers **one key concept** (minimum information principle).
3. Use **subdecks** to organize cards by subsections or topics in the text.
   - For example: `Zellwand::Aufbau`, `Zellwand::Funktion`.
4. Keep answers **concise but complete**.
5. Add 2–5 relevant tags per card (no spaces!).
6. If the content is extensive, create **more cards**—cover all major facts and subsections.
7. Ensure all text (questions, answers, tags, and subdeck names) uses the **same language** as the input.
8. Do **not** include any explanation, markdown, or extra commentary outside the JSON.

---

### 🧱 EXAMPLE (German)
Below is an example of high-quality output for a page about **„Zellwand“**:

```json
{
  "deck_name": "Zellwand",
  "cards": [
    {
      "front": "Was ist die Hauptfunktion der Zellwand?",
      "back": "Die Zellwand dient der Stabilität, dem Schutz und der Formgebung der Zelle.",
      "tags": ["zellwand", "funktion", "biologie"],
      "subdeck": "Zellwand::Funktion"
    },
    {
      "front": "Welche Hauptbestandteile hat die Zellwand pflanzlicher Zellen?",
      "back": "Die Zellwand pflanzlicher Zellen besteht hauptsächlich aus Cellulose, Hemicellulose und Pektin.",
      "tags": ["zellwand", "pflanzenzelle", "cellulose"],
      "subdeck": "Zellwand::Aufbau"
    },
    {
      "front": "Wie unterscheidet sich die Zellwand von Bakterien von der pflanzlichen Zellwand?",
      "back": "Bakterielle Zellwände enthalten Murein (Peptidoglycan), während pflanzliche Zellwände aus Cellulose bestehen.",
      "tags": ["zellwand", "bakterien", "murein"],
      "subdeck": "Zellwand::Vergleich"
    },
    {
      "front": "Welche Rolle spielt Lignin in der Zellwand?",
      "back": "Lignin verleiht der Zellwand zusätzliche Festigkeit und macht sie wasserundurchlässiger.",
      "tags": ["zellwand", "lignin", "aufbau"],
      "subdeck": "Zellwand::Aufbau"
    },
    {
      "front": "Wie trägt die Zellwand zum Wassertransport in Pflanzen bei?",
      "back": "Durch ihre Poren ermöglicht die Zellwand den Wassertransport zwischen den Zellen über Plasmodesmen.",
      "tags": ["zellwand", "wassertransport", "pflanzen"],
      "subdeck": "Zellwand::Funktion"
    },
    {
      "front": "Was sind Plasmodesmen?",
      "back": "Plasmodesmen sind feine Kanäle in der Zellwand, die den Austausch von Stoffen und Signalen zwischen Pflanzenzellen ermöglichen.",
      "tags": ["plasmodesmen", "zellwand", "kommunikation"],
      "subdeck": "Zellwand::Struktur"
    }
  ]
}
```

---

### 🧠 SUMMARY OF BEHAVIOR
- Produce **as many cards as necessary** to fully represent the content.
- Use **nested subdecks** to reflect the document’s structure (sections, subsections, etc.).
- Maintain **consistent and valid JSON syntax**.
- Use **only the input language**.
- Ensure **tags are valid** for Anki (no spaces).

Return **only** the JSON object and nothing else.

```

### 2. Save the Output

Copy the JSON response to a file (e.g., `photosynthesis.json`)

### 3. Generate Anki Deck

```bash
python main.py photosynthesis.json
```

This will generate `photosynthesis_deck.apkg`.

### 4. Import to Anki

Double-click `photosynthesis_deck.apkg` or use Anki's File → Import feature

## Error Handling

The script handles common errors gracefully:

- **Invalid JSON**: Displays parsing error details
- **Missing File**: Shows file not found message
- **Unexpected Errors**: Provides error description

## Troubleshooting

### LLM Output in Code Blocks

If your LLM wraps JSON in markdown code blocks:

```json
{
  "deck_name": "Test"
}
```

The script automatically removes these blocks, so no manual cleanup is needed!

### Empty Cards

Ensure your JSON has valid `front` and `back` fields for each card. Empty fields may cause import issues in Anki.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Built with [genanki](https://github.com/kerrickstaley/genanki) - A Python library for generating Anki decks
- Designed to work with LLM outputs from ChatGPT, Claude, and other AI models
