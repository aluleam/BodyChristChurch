# Body of Christ Church - Translation System

## Supported languages

- English
- French
- Swahili

All six translation directions are supported through
direct translation or translation via English.

## Requirements

- Python 3.12 for the translation environment
- Argos Translate
- Internet access for initial model installation

## Installation

Run from the project root:

    python3.12 -m venv .venv-translate
    source .venv-translate/bin/activate
    python -m pip install -r translation/requirements.txt
    python scripts/setup_translation_models.py

## Usage

Activate the main website environment:

    source .venv/bin/activate
    python manage.py

Choose manual or automatic translation when adding
or editing multilingual content.

## Features

- Local machine translation
- No translation API fees
- Custom terminology dictionary
- Approved phrase translations
- Manual correction and approval
- Manual fallback when translation fails

## Terminology

Edit translation/terminology.json to maintain
approved church names, choir names and phrases.

## Testing

    python tests/test_translation_integration.py
    python tests/test_management.py
    python tests/test_translation_workflow.py

The workflow test requires interactive keyboard input
and the installed translation models.

## Limitations

Machine-generated translations require human review.

MiniSBD uses an English sentence-splitting fallback
for Swahili.

Translation models and virtual environments remain
local and are not deployed to GitHub Pages.
