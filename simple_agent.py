import re

class Memory:
    def __init__(self):
        self.semantic_memory = {}
        self.episodic_memory = []

    def store_fact(self, key, value):
        self.semantic_memory[key.lower()] = value

    def recall_fact(self, key):
        return self.semantic_memory.get(key.lower(), "I don't know that yet.")

    def store_episode(self, event):
        self.episodic_memory.append(event)

    def recall_episode(self):
        return self.episodic_memory[-1] if self.episodic_memory else "No episodes yet."


# ─────────────────────────────────────────────
# KEY CHANGE 1: Extract question type + subject
# ─────────────────────────────────────────────
# Before: only "capital of X" was parsed.
# Now: a single helper extracts (question_word, key) from any question pattern:
#   "what is X"   → ("what",  X)
#   "who is X"    → ("who",   X)
#   "where is X"  → ("where", X)
#   "when is X"   → ("when",  X)
# This avoids duplicating parse logic across both agents.

def parse_question(text):
    """
    Returns (question_word, subject) or (None, None) if no pattern matched.
    question_word is one of: 'what', 'who', 'where', 'when'
    subject is the normalised key to look up in semantic_memory.
    """
    match = re.match(r'^(what|who|where|when)\s+is\s+(.+?)\??$', text.strip(), re.IGNORECASE)
    if match:
        return match.group(1).lower(), match.group(2).strip().lower()
    return None, None


# ─────────────────────────────────────────────────────────────────────
# KEY CHANGE 2: teach now stores a typed key, e.g. "president of china"
# ─────────────────────────────────────────────────────────────────────
# Before: "teach capital of france Paris" stored key = "capital of france"
# Now:    the same format works for ANY multi-word key:
#           "teach president of china xijinping"  → key="president of china"
#           "teach eiffel tower Paris"             → key="eiffel tower"
#           "teach independence day 14_July"       → key="independence day"
# No new function needed — the existing split-on-last-word logic already
# handles this; we just removed the restriction to "capital" topics.

def parse_teach(text):
    """
    Parses 'teach <key> <value>' and returns (key, value) or (None, None).
    The last whitespace-separated token is the value; everything else is the key.
    Underscores in the value are replaced with spaces for nicer display.
    """
    parts = text.split()
    if len(parts) < 3:
        return None, None
    key   = " ".join(parts[1:-1]).lower()
    value = parts[-1].replace("_", " ")   # "14_July" → "14 July"
    return key, value


# ─────────────────────────────────────────────────────────────────────
# KEY CHANGE 3: simple_agent understands who/where/when, not just capital
# ─────────────────────────────────────────────────────────────────────
# Before: only checked `if "capital" in user_input` and built a hard-coded key.
# Now:    uses parse_question() so every question word is handled uniformly.

def simple_agent():
    print("Ask 'what/who/where/when is X', or type 'exit' to quit.")
    while True:
        user_input = input("You: ").strip().lower()
        if user_input in ["exit", "quit"]:
            break
        memory.store_episode(f"User: {user_input}")

        question_word, subject = parse_question(user_input)

        if question_word and subject:
            answer = memory.recall_fact(subject)
            if answer == "I don't know that yet.":
                response = (f"I don't know yet. "
                            f"Teach me with: teach {subject} <answer>")
            else:
                response = f"{answer}"
        else:
            response = ("I only understand 'what/who/where/when is X' questions. "
                        "To teach me something new, use learning_agent().")

        print("Agent:", response)
        memory.store_episode(f"Agent: {response}")


# ─────────────────────────────────────────────────────────────────────
# KEY CHANGE 4: learning_agent handles who/where/when in addition to what
# ─────────────────────────────────────────────────────────────────────
# Before: only `elif user_input.startswith("what is")` was recognised.
# Now:    uses the same parse_question() helper, so who/where/when all work.

def learning_agent():
    print("Commands:")
    print("  teach <key> <value>          e.g. teach president of china xijinping")
    print("  what/who/where/when is <X>   e.g. who is president of china")
    print("  exit")
    while True:
        user_input = input("You: ").strip().lower()
        if user_input == "exit":
            break
        memory.store_episode(f"User: {user_input}")

        if user_input.startswith("teach"):
            key, value = parse_teach(user_input)
            if key and value:
                memory.store_fact(key, value)
                response = f"Got it! I learned that '{key}' → '{value}'."
            else:
                response = "Format: teach <key words> <value>  e.g. teach capital of italy Rome"

        else:
            question_word, subject = parse_question(user_input)
            if question_word and subject:
                answer = memory.recall_fact(subject)
                response = answer
            else:
                response = "I don't understand. Use 'what/who/where/when is X' or 'teach X Y'."

        memory.store_episode(f"Agent: {response}")
        print("Agent:", response)


def process_user_input(user_input):
    """
    Handles one turn of user input for UI integrations (e.g., Streamlit).
    Supports:
      - teach <key> <value>
      - what/who/where/when is <X>
    Returns the agent response string.
    """
    normalized_input = user_input.strip().lower()
    memory.store_episode(f"User: {normalized_input}")

    if normalized_input.startswith("teach"):
        key, value = parse_teach(normalized_input)
        if key and value:
            memory.store_fact(key, value)
            response = f"Got it! I learned that '{key}' -> '{value}'."
        else:
            response = "Format: teach <key words> <value>  e.g. teach capital of italy Rome"
    else:
        question_word, subject = parse_question(normalized_input)
        if question_word and subject:
            answer = memory.recall_fact(subject)
            if answer == "I don't know that yet.":
                response = f"I don't know yet. Teach me with: teach {subject} <answer>"
            else:
                response = answer
        else:
            response = "I don't understand. Use 'what/who/where/when is X' or 'teach X Y'."

    memory.store_episode(f"Agent: {response}")
    return response


# ══════════════════════════════════════════
#  DEMO — runs automatically, no input needed
# ══════════════════════════════════════════

memory = Memory()
memory.store_fact("capital of france", "Paris")

SEP = "─" * 52

def demo_teach(cmd):
    print(f"\nYou:   {cmd}")
    key, value = parse_teach(cmd)
    if key and value:
        memory.store_fact(key, value)
        print(f"Agent: Got it! I learned that '{key}' → '{value}'.")

def demo_ask(cmd):
    print(f"\nYou:   {cmd}")
    qw, subj = parse_question(cmd)
    if qw and subj:
        ans = memory.recall_fact(subj)
        print(f"Agent: {ans}")
    else:
        print("Agent: I don't understand that question.")

if __name__ == "__main__":
    # ── Round 1: teach president of china ──
    print(SEP)
    print("ROUND 1 — teach president of china")
    print(SEP)
    demo_teach("teach president of china xijinping")

    demo_ask("what is president of china")   # stored key matches → hit
    demo_ask("who is president of china")    # same key via parse_question → hit
    demo_ask("who is president of usa")      # not taught yet → miss

    # ── Round 2: teach president of usa ──
    print(f"\n{SEP}")
    print("ROUND 2 — teach president of usa")
    print(SEP)
    demo_teach("teach president of usa trumpet")

    demo_ask("what is president of china")
    demo_ask("who is president of china")
    demo_ask("who is president of usa")

    # ── Round 3: where / when ──
    print(f"\n{SEP}")
    print("ROUND 3 — where / when")
    print(SEP)
    demo_teach("teach eiffel tower Paris")
    demo_teach("teach independence day 14_July")

    demo_ask("where is eiffel tower")
    demo_ask("when is independence day")

    print(f"\n{SEP}")
    print("Final semantic memory:", memory.semantic_memory)