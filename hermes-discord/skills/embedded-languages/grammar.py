"""Tokenise wetware's text-with-embedded-languages (see SKILL.md §1). Standard library only.

    python3 grammar.py "PING ( ENSURE Alive ) { Discord Hermes Agent }"
"""
import json
import re
import sys

TOKENS = [
    ("fence", r"```[\w+-]*\n.*?```"),
    ("task", r"^#{1,3} \\?\[[\w-]+\\?\][\w./+-]+"),
    ("amend", r"^\\?\*(?=\S)"),
    ("check", r"^\s*- \[[ x]\]"),
    ("ref", r"\[[^\]\n]+\]\(<?[^)\s>]+>?\)"),
    ("setting", r"\\?\[[\w.-]+=[^\]\n]+\\?\]"),
    ("rtype", r"<[\w-]+/>"),
    ("section", r"</?[\w-]+>"),
    ("gotcha", r"<![^>\n]*>?"),
    ("agent", r"(?<![\w.])@[\w-]+"),
    ("flag", r"(?<![\w-])--[A-Za-z][\w-]*"),
    ("note", r"(?<=\s)-- [^\n]+"),
    ("tag", r"(?<![\w%])%[A-Za-z][\w-]*"),
    ("var", r"\${1,2}[A-Za-z_][\w.]*"),
    ("bind", r"::"),
    ("flow", r"<-|->|(?<=\s)~(?=\s)"),
    ("question", r"\?[^?\n]+\?"),
    ("op", r"(?<![\w./\-\[])(?:[A-Z]{2,}(?:-[A-Z]+)*)(?![\w./\]-])"),
    ("open", r"[{(]"),
    ("close", r"[})]"),
    ("end", r";"),
]
PATTERN = re.compile("|".join(f"(?P<{k}>{p})" for k, p in TOKENS), re.S | re.M)
# Capitalised words that are acronyms in the team's messages, not operators.
NOT_OPS = {"A", "I", "AI", "API", "PR", "URL", "JSON", "README", "DNA", "RNA", "UX", "MIT", "BSL", "HITL", "A2A", "A2H"}


def tokens(text):
    """Return [(kind, text)] for every grammar construct in the message."""
    out = []
    for m in PATTERN.finditer(text):
        kind, value = m.lastgroup, m.group()
        if kind == "op" and (value in NOT_OPS or len(value) < 2):
            continue
        out.append((kind, value.strip()))
    return out


def balanced(text):
    """True if every { and ( outside fences and refs is closed in order."""
    text = re.sub(r"```.*?```|\[[^\]\n]+\]\([^)]*\)", "", text, flags=re.S)
    stack = []
    for ch in text:
        if ch in "{(":
            stack.append("})"["{(".index(ch)])
        elif ch in "})":
            if not stack or stack.pop() != ch:
                return False
    return not stack


def deliverable(text):
    """The text after the last RETURN, outside fences, up to ';', '-- ' or end of line, else None."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    found = re.findall(r"\bRETURN\s+([^;\n]+?)\s*(?:;|\\?--\s|$)", text, re.M)
    return found[-1] if found else None


if __name__ == "__main__":
    msg = " ".join(sys.argv[1:]) or sys.stdin.read()
    print(json.dumps({"tokens": tokens(msg), "balanced": balanced(msg), "return": deliverable(msg)}, ensure_ascii=False, indent=1))
