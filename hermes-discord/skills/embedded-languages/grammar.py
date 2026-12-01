"""Tokenise wetware's text-with-embedded-languages (see SKILL.md §1). Standard library only.

    python3 grammar.py "PING ( ENSURE Alive ) { Discord Hermes Agent }"
"""
import json
import re
import sys

TOKENS = [
    ("fence", r"(?P<ticks>`{3,})[\w+-]*\n.*?(?P=ticks)"),
    ("task", r"^#{1,3} \\?\[[\w-]+\\?\][\w./+-]+"),
    ("amend", r"^\\?\*(?=\S)"),
    ("check", r"^\s*- \[[ x]\]"),
    ("ref", r"\[[^\]\n]+\]\((?:<[^>\n]+>|[^)\s]+)\)"),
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
FENCE = re.compile(r"(`{3,})[\w+-]*\n.*?\1", re.S)
REF = re.compile(r"\[[^\]\n]+\]\((?:<[^>\n]+>|[^)\s]+)\)")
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
    text = REF.sub("", FENCE.sub("", text))
    stack = []
    for ch in text:
        if ch in "{(":
            stack.append("})"["{(".index(ch)])
        elif ch in "})":
            if not stack or stack.pop() != ch:
                return False
    return not stack


def _mask(text):
    """Same-length copy with fences, links and the body of '-- ' notes blanked, so their contents are never operators."""
    out = list(text)
    spans = [m.span() for m in FENCE.finditer(text)] + [m.span() for m in REF.finditer(text)]
    spans += [(m.start() + 3, m.end()) for m in re.finditer(r"(?<=\s)-- [^\n]+", text)]
    for a, b in spans:
        out[a:b] = "x" * (b - a)
    return "".join(out)


def deliverable(text):
    """The text after the last RETURN outside fences, links and notes, up to ';', '-- ' or end of line, else None."""
    masked = _mask(text)
    starts = list(re.finditer(r"\bRETURN\s+", masked))
    if not starts:
        return None
    a = starts[-1].end()
    end = re.compile(r";|\\?--\s|\n").search(masked, a)
    found = text[a:end.start() if end else len(text)].strip()
    return found or None


if __name__ == "__main__":
    msg = " ".join(sys.argv[1:]) or sys.stdin.read()
    print(json.dumps({"tokens": tokens(msg), "balanced": balanced(msg), "return": deliverable(msg)}, ensure_ascii=False, indent=1))
