"""python3 test_grammar.py: real messages from the team's Linear (WET project), plus edge cases (a RETURN with a --flag, RETURN inside fences, links and notes, nested fences; P13/H1 that are not operators)."""
from grammar import balanced, deliverable, tokens

CASES = [
    ("PING ( ENSURE Alive ) { Discord Hermes Agent }", {"op": ["PING", "ENSURE"]}, None),
    ("PERMIT, CONNECT { Discord.HermesBot :: [Github.issues](<https://docs.github.com/en/issues>) } IN wetwareorg @devin",
     {"op": ["PERMIT", "CONNECT", "IN"], "bind": ["::"], "agent": ["@devin"], "ref": ["[Github.issues](<https://docs.github.com/en/issues>)"]}, None),
    ("ROLE [Artist](<https://civilization.fandom.com/wiki/Great_Artist_(Civ6)>) MODEL 'claude\\[latest\\]'\n\nARTEFACT Canvas",
     {"op": ["ROLE", "MODEL", "ARTEFACT"], "ref": ["[Artist](<https://civilization.fandom.com/wiki/Great_Artist_(Civ6)>)"]}, None),
    ("Yes { SETUP Routine }", {"op": ["SETUP"]}, None),
    ("\\*ALLOW sleeping BUT change Discord.status_icon 🌙", {"amend": ["\\*"], "op": ["ALLOW", "BUT"]}, None),
    ("PLAN { ? USE CloudFlare Workers ? Not Apps }", {"op": ["PLAN"], "question": ["? USE CloudFlare Workers ?"]}, None),
    ("@cursor \\[model=gemini-3.8-flash\\]\n\nRULE [WET-98](<https://linear.app/mchu001/issue/WET-98>)\n\nRETURN top-1 <url/>",
     {"agent": ["@cursor"], "setting": ["\\[model=gemini-3.8-flash\\]"], "op": ["RULE", "RETURN"], "rtype": ["<url/>"]}, "top-1 <url/>"),
    ("[MCHU-91](https://linear.app/mchu001/issue/MCHU-91)  MAPREDUCE; RETURN MinSet(UX elements) \n\n\\-- 1 block natural language each",
     {"op": ["MAPREDUCE", "RETURN"], "end": [";"]}, "MinSet(UX elements)"),
    ("@devin --Fusion { \n\nCONCEPTS [research](<https://github.com/wetwareorg/research>)\n\nARTEFACTS [studio](<https://github.com/wetwareorg/studio>)\n\n}",
     {"agent": ["@devin"], "flag": ["--Fusion"], "op": ["CONCEPTS", "ARTEFACTS"]}, None),
    ("[iframes](<https://docs.discord.com/developers/activities/how-activities-work>) working in the Discord Chat {\n\n[threejs](<https://threejs.org/>) --True\n\n} %HermesBot",
     {"flag": ["--True"], "tag": ["%HermesBot"]}, None),
    ("## \\[research\\]bio-interface-minlib\n\nUSING [Seed: startup](<https://x.com/torchhealth?s=11>) {\n\n}",
     {"task": ["## \\[research\\]bio-interface-minlib"], "op": ["USING"]}, None),
    ("USE X ( NAVIGATE social network \\~ target );", {"op": ["USE", "NAVIGATE"], "end": [";"]}, None),
    ("RETURN Page.Summary --short;\n```\nRETURN not-this\n```", {"flag": ["--short"]}, "Page.Summary --short"),
    ("THEORY [RETURN policy](<https://e.x/a;b>) RETURN [page](<https://e.x/a;b>) -- RETURN not-this", {"op": ["THEORY"]}, "[page](<https://e.x/a;b>)"),
    ("RETURN Answer\n````\n```\nRETURN example\n```\n````", {"fence": 1}, "Answer"),
    ("ANCHOR P13 ( H1 ) { WET-94 }", {"op": ["ANCHOR"]}, None),
    ("```\n<principles>\n- minimum engineering idiot index\n</principles>\n```", {"fence": 1}, None),
]


NOT_OP = {"ANCHOR P13 ( H1 ) { WET-94 }": ["P13", "H1", "WET-94"]}


def main():
    fails = 0
    for text, bad in NOT_OP.items():
        ops = [v for k, v in tokens(text) if k == "op"]
        if any(b in ops for b in bad):
            fails += 1
            print(f"FAIL op over-match: {ops}")
    for text, want, ret in CASES:
        got = tokens(text)
        for kind, values in want.items():
            have = [v for k, v in got if k == kind]
            ok = len(have) == values if isinstance(values, int) else all(v in have for v in values)
            if not ok:
                fails += 1
                print(f"FAIL {kind}: want {values}, got {have} in {text[:50]!r}")
        if not balanced(text):
            fails += 1
            print(f"FAIL unbalanced: {text[:50]!r}")
        if deliverable(text) != ret:
            fails += 1
            print(f"FAIL return: want {ret!r}, got {deliverable(text)!r}")
    print(f"{len(CASES)} messages, {fails} failures")
    raise SystemExit(1 if fails else 0)


if __name__ == "__main__":
    main()
