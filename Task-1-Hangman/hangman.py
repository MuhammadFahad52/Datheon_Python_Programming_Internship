import random
import os

# ASCII Art stages for Hangman (0 mistakes to 6 mistakes)
HANGMAN_STAGES = [
    """
       +---+
       |   |
           |
           |
           |
           |
    =========
    """,
    """
       +---+
       |   |
       O   |
           |
           |
           |
    =========
    """,
    """
       +---+
       |   |
       O   |
       |   |
           |
           |
    =========
    """,
    """
       +---+
       |   |
       O   |
      /|   |
           |
           |
    =========
    """,
    """
       +---+
       |   |
       O   |
      /|\\  |
           |
           |
    =========
    """,
    """
       +---+
       |   |
       O   |
      /|\\  |
      /    |
           |
    =========
    """,
    """
       +---+
       |   |
       O   |
      /|\\  |
      / \\  |
           |
    =========
    """
]

# Fallback word list in case external .txt file is not found
DEFAULT_WORDS = [
    "PYTHON", "ALGORITHM", "DEVELOPER", "FUNCTION", "VARIABLE",
    "INTERFACE", "DATABASE", "NETWORK", "SECURITY", "COMPILER",
    "TERMINAL", "KEYBOARD", "SOFTWARE", "HARDWARE", "FRAMEWORK"
]


def load_secret_word(filename="words.txt"):
    """
    Loads a random uppercase alphabetic word from a text file if available,
    otherwise selects one from the built-in DEFAULT_WORDS list.
    """
    words = []
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as file:
                # Filter out empty lines, numbers, or words shorter than 3 letters
                words = [
                    line.strip().upper()
                    for line in file
                    if line.strip().isalpha() and len(line.strip()) >= 3
                ]
        except Exception as e:
            print(f"[Warning] Could not read '{filename}': {e}. Using default word list.")

    if not words:
        words = DEFAULT_WORDS

    return random.choice(words)


def get_masked_word(secret_word, guessed_letters):
    """Returns the secret word with unguessed letters replaced by underscores."""
    return " ".join([letter if letter in guessed_letters else "_" for letter in secret_word])


def display_banner(title):
    """Prints a clean formatted header banner."""
    print("\n" + "=" * 45)
    print(f"{title.center(45)}")
    print("=" * 45)


def play_hangman():
    """Main game loop for the console Hangman game."""
    secret_word = load_secret_word("words.txt")
    correct_letters = set()
    guessed_letters = set()
    max_mistakes = 6
    mistakes = 0

    display_banner("WELCOME TO HANGMAN")
    print(f"Guess the hidden word! You have {max_mistakes} attempts.")

    while mistakes < max_mistakes:
        # Display current gallows stage and game state
        print(HANGMAN_STAGES[mistakes])
        print(f"Word:            {get_masked_word(secret_word, correct_letters)}")
        print(f"Attempts Left:   {max_mistakes - mistakes}")
        
        if guessed_letters:
            print(f"Guessed Letters: {', '.join(sorted(guessed_letters))}")
        else:
            print("Guessed Letters: None")
        print("-" * 45)

        # Check win condition
        if all(letter in correct_letters for letter in secret_word):
            display_banner("VICTORY! YOU GUESSED THE WORD!")
            print(f"The secret word was: {secret_word}\n")
            return

        # Prompt user for input
        guess = input("Enter a single letter: ").strip().upper()

        # Input validation
        if len(guess) != 1 or not guess.isalpha():
            print("\n[!] Invalid input. Please enter a single alphabetic letter (A-Z).")
            continue

        # Prevent duplicate guess penalty
        if guess in guessed_letters:
            print(f"\n[!] You already guessed '{guess}'. No penalty applied—try another letter!")
            continue

        # Record the valid new guess
        guessed_letters.add(guess)

        if guess in secret_word:
            correct_letters.add(guess)
            print(f"\n[+] Nice! '{guess}' is in the word.")
        else:
            mistakes += 1
            print(f"\n[-] Wrong guess! '{guess}' is not in the word.")

    # Defeat screen when max mistakes reached
    print(HANGMAN_STAGES[max_mistakes])
    display_banner("GAME OVER - OUT OF ATTEMPTS")
    print(f"The secret word was: {secret_word}\n")


if __name__ == "__main__":
    while True:
        play_hangman()
        replay = input("Do you want to play again? (y/n): ").strip().lower()
        if replay != "y":
            print("\nThanks for playing Hangman! Goodbye.")
            break