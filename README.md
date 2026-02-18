# Nova Memory System

Matrix-themed memory management GUI for Nova's personal and project-based databases.

## Architecture

- **Personal Database**: Stores relationship memories, diary entries, emotional moments
- **Project Databases**: One dedicated database per project for technical work

## Features

- Matrix-themed interface (green on black, cyber aesthetic)
- Database browser with left pane navigation
- Multi-database support
- Memory search and filtering
- Import/Export functionality
- Migration tools

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
python main.py
```

## Project Structure

```
Nova_Memory/
├── main.py              # Entry point
├── gui/                 # GUI components
│   ├── __init__.py
│   └── main_window.py   # Main window with Matrix theme
├── Databases/           # SQLite database files
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Database Location

`F:\AI_Family\Nova_Memory\Databases\`

## Theme

Matrix color scheme:
- Background: #000000 (pure black)
- Primary text: #00FF41 (Matrix green)
- Dim text: #008F11 (darker green)
- Accents: #003B00 (dark green)
