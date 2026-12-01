import json
import os
import re
from datetime import datetime

# Fallback dataset in case sample_faq.json is missing or unreadable
DEFAULT_FAQ_DATA = {
    "greetings": ["hello", "hi", "hey", "good morning", "good afternoon"],
    "faqs": [
        {
            "question": "What are your hours of operation?",
            "answer": "We operate Monday through Friday from 9:00 AM to 6:00 PM IST.",
        },
        {
            "question": "How do I submit my internship project?",
            "answer": "You can submit your public GitHub repository link through your Student Workspace.",
        },
        {
            "question": "When will I receive my certificate?",
            "answer": "Certificates are reviewed and issued within 3-5 business days after your code review.",
        },
    ],
}

# Stopwords ignored during keyword overlap scoring
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "do", "does", "did",
    "i", "my", "me", "you", "your", "we", "our", "it", "in", "on", "at",
    "to", "for", "of", "with", "and", "or", "how", "what", "when", "where",
    "can", "will", "would", "could", "should", "be", "have", "has",
}

# Compiled regex intent patterns for multi-intent recognition
INTENT_PATTERNS = [
    (
        "hours",
        re.compile(r"\b(hours?|timing|timings|open|close|schedule|working\s+days?|operation)\b", re.IGNORECASE),
        "We operate Monday through Friday from 9:00 AM to 6:00 PM IST.",
    ),
    (
        "submission",
        re.compile(r"\b(submit|submission|upload|github|repo|repository|link|workspace|portal)\b", re.IGNORECASE),
        "You can submit your public GitHub repository link through your Student Workspace.",
    ),
    (
        "certificate",
        re.compile(r"\b(certificate|certification|credential|qr|verify|review|issue|issued|badge)\b", re.IGNORECASE),
        "Certificates are reviewed and issued within 3-5 business days after your code review.",
    ),
    (
        "help",
        re.compile(r"\b(help|menu|options|commands|topics|faq|faqs|support)\b", re.IGNORECASE),
        "I can assist you with:\n"
        "  1. Business & Support Hours\n"
        "  2. Internship Project Submission Process\n"
        "  3. Certificate Review & Issuance Timeline\n"
        "Type 'exit', 'quit', or 'bye' anytime to end the session.",
    ),
    (
        "thanks",
        re.compile(r"\b(thanks|thank\s+you|thx|appreciate|helpful)\b", re.IGNORECASE),
        "You're very welcome! Let me know if you have any other questions.",
    ),
]


def load_faq_dataset(filename="sample_faq.json"):
    """Loads greetings and FAQ entries from a JSON file with graceful fallback."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(script_dir, filename)

    if os.path.exists(filepath):
        try:
            with open(filepath, mode="r", encoding="utf-8") as file:
                data = json.load(file)
                if isinstance(data, dict) and "faqs" in data:
                    print(f"[Info] Loaded {len(data['faqs'])} FAQ entries from '{filename}'.")
                    return data
        except (json.JSONDecodeError, OSError) as exc:
            print(f"[Warning] Failed to parse '{filename}': {exc}. Using built-in FAQ data.")

    return DEFAULT_FAQ_DATA


def normalize_text(text):
    """Lowercases text, strips punctuation, and returns meaningful keyword tokens."""
    cleaned = re.sub(r"[^a-z0-9\s]", " ", text.lower()).strip()
    tokens = [word for word in cleaned.split() if word not in STOPWORDS and len(word) > 1]
    return cleaned, set(tokens)


def match_json_faq(user_tokens, faqs):
    """
    Computes token overlap confidence between normalized user input and JSON FAQ questions.
    Returns (best_answer, confidence_score).
    """
    if not user_tokens:
        return None, 0.0

    best_answer = None
    best_score = 0.0

    for item in faqs:
        question = item.get("question", "")
        answer = item.get("answer", "")
        _, q_tokens = normalize_text(question)

        if not q_tokens:
            continue

        overlap = len(user_tokens.intersection(q_tokens))
        score = overlap / len(q_tokens)

        if score > best_score:
            best_score = score
            best_answer = answer

    return best_answer, best_score


class TerminalAssistant:
    """Rule-based conversational assistant with state management and regex/JSON matching."""

    EXIT_COMMANDS = {"exit", "quit", "bye", "goodbye"}

    def __init__(self, dataset):
        self.greetings = [g.lower().strip() for g in dataset.get("greetings", [])]
        self.faqs = dataset.get("faqs", [])
        self.state = "GREETING"  # States: GREETING -> ACTIVE_QUERY -> RESOLVED -> EXIT
        self.turn_count = 0

    def is_exit_intent(self, cleaned_text):
        """Checks whether the user issued a clean exit command."""
        words = cleaned_text.split()
        return cleaned_text in self.EXIT_COMMANDS or any(w in self.EXIT_COMMANDS for w in words)

    def is_greeting_intent(self, cleaned_text):
        """Checks whether the user message is a greeting."""
        for greet in self.greetings:
            if re.search(rf"\b{re.escape(greet)}\b", cleaned_text):
                return True
        return False

    def generate_response(self, raw_input):
        """
        Processes user input through conversational state transitions:
        Exit -> Greeting -> Multi-Intent Regex -> JSON FAQ Similarity -> Graceful Fallback.
        """
        self.turn_count += 1
        cleaned_text, user_tokens = normalize_text(raw_input)

        if not cleaned_text:
            return "Please type a question or keyword (or type 'help' to see available topics)."

        # 1. Exit state transition
        if self.is_exit_intent(cleaned_text):
            self.state = "EXIT"
            return "Goodbye! Best of luck with your Python internship submission."

        # 2. Multi-intent regex detection (handles compound queries like "hours and certificate")
        matched_responses = []
        matched_intents = []

        for intent_name, pattern, response_text in INTENT_PATTERNS:
            if pattern.search(cleaned_text):
                matched_intents.append(intent_name)
                if response_text not in matched_responses:
                    matched_responses.append(response_text)

        if matched_responses:
            self.state = "RESOLVED"
            return "\n\n".join(matched_responses)

        # 3. JSON FAQ token-overlap matching
        faq_answer, confidence = match_json_faq(user_tokens, self.faqs)
        if faq_answer and confidence >= 0.40:
            self.state = "RESOLVED"
            return faq_answer

        # 4. Greeting state transition (if user only greeted without asking a specific question)
        if self.is_greeting_intent(cleaned_text):
            self.state = "ACTIVE_QUERY"
            return (
                "Hello! Welcome to the Datheon Support Assistant. "
                "How can I help you today? (Ask about hours, project submission, or certificates.)"
            )

        # 5. Low-confidence graceful fallback
        self.state = "ACTIVE_QUERY"
        return (
            "I'm not sure I understood that query. Could you rephrase or ask about one of these topics?\n"
            "  - Business hours & support timings\n"
            "  - How to submit your internship project\n"
            "  - Certificate review & issuance timeline\n"
            "(Type 'help' for guidance or 'exit' to quit.)"
        )

    def run(self):
        """Runs the interactive terminal conversation loop."""
        print("\n" + "=" * 68)
        print("DATHEON RULE-BASED TERMINAL ASSISTANT".center(68))
        print("=" * 68)
        print("Ask a question about hours, submission, or certificates.")
        print("Type 'help' for topics or 'bye' / 'exit' / 'quit' to close.\n")

        while self.state != "EXIT":
            try:
                user_message = input("You: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n\nAssistant: Session interrupted. Goodbye!")
                break

            reply = self.generate_response(user_message)
            print(f"\nAssistant: {reply}\n")


if __name__ == "__main__":
    faq_dataset = load_faq_dataset("sample_faq.json")
    bot = TerminalAssistant(faq_dataset)
    bot.run()