# Datheon Python Programming Internship

This repository contains all four project implementations for the **Datheon Self-Paced Python Programming Internship**, built using Python 3 standard libraries with modular design, input validation, and structured file handling.

## Repository Structure

```text
Datheon_Python_Programming_Internship/
├── Task-1-Hangman/
│   ├── hangman.py
│   └── words.txt
├── Task-2-Stock-Portfolio/
│   ├── portfolio.py
│   ├── sp500_tickers.csv
│   └── portfolio_summary.csv
├── Task-3-File-Organizer/
│   └── organizer.py
├── Task-4-Terminal-Chatbot/
│   ├── chatbot.py
│   └── sample_faq.json
└── README.md
```

## Projects Overview

### 1. Hangman Word Guessing Game (`Task-1-Hangman/`)
- **Description:** An interactive console game where the player guesses a hidden word letter-by-letter within 6 attempts.
- **Key Features:** Dynamic ASCII gallows progression, duplicate guess detection without penalty deduction, external `.txt` word-list loading with built-in fallback words, and replay support.

### 2. Stock Portfolio Performance Tracker (`Task-2-Stock-Portfolio/`)
- **Description:** A CLI investment tracking utility that computes real-time portfolio valuation and percentage profit/loss per holding.
- **Key Features:** S&P 500 ticker validation against `sp500_tickers.csv`, weighted average buy-price calculation for repeat entries, formatted summary tables, and automated CSV export to `portfolio_summary.csv`.

### 3. Automated File Organizer & Cleanup Utility (`Task-3-File-Organizer/`)
- **Description:** An autonomous directory cleanup script that categorizes and relocates cluttered files into organized subfolders (`/Documents`, `/Images`, `/Videos`, `/Archives`, `/Code`, `/Others`).
- **Key Features:** Uses `os.scandir()`, `pathlib`, and `shutil.move()`, includes automatic filename collision resolution (`_1`, `_2`), handles `PermissionError` and `FileExistsError` safely, and supports a built-in `DEMO` test mode.

### 4. Rule-Based Interactive Terminal Assistant / Chatbot (`Task-4-Terminal-Chatbot/`)
- **Description:** A conversational terminal support assistant capable of multi-intent recognition and FAQ resolution.
- **Key Features:** Uses compiled regular expressions (`re`), token-overlap matching against `sample_faq.json`, conversational state transitions (`GREETING` -> `ACTIVE_QUERY` -> `RESOLVED` -> `EXIT`), graceful low-confidence fallbacks, and clean exit handling.

## Prerequisites

- **Python 3.8+** (uses Python standard libraries only: `random`, `os`, `csv`, `glob`, `datetime`, `shutil`, `pathlib`, `re`, `json`).

## How to Run

Clone the repository and run each task from its respective directory:

```bash
git clone https://github.com/MuhammadFahad52/Datheon_Python_Programming_Internship.git
cd Datheon_Python_Programming_Internship
```

- **Task 1 — Hangman Game:**
  ```bash
  cd Task-1-Hangman
  python hangman.py
  ```

- **Task 2 — Stock Portfolio Tracker:**
  ```bash
  cd Task-2-Stock-Portfolio
  python portfolio.py
  ```

- **Task 3 — Automated File Organizer:**
  ```bash
  cd Task-3-File-Organizer
  python organizer.py
  ```

- **Task 4 — Terminal Chatbot:**
  ```bash
  cd Task-4-Terminal-Chatbot
  python chatbot.py
  ```