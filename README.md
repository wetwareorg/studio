# studio

Artefacts of wetware 🦋. Concepts live in [wetwareorg/research](https://github.com/wetwareorg/research).

- [`hermes-discord/`](hermes-discord/): the Hermes Discord interface (WET-161). [`SOUL.md`](hermes-discord/SOUL.md) sets how Hermes reads and writes text with embedded languages. The [`embedded-languages`](hermes-discord/skills/embedded-languages/SKILL.md) skill holds the grammar and the block-per-language table, and Hermes registers it as the `/embedded-languages` slash command. [`config.yaml`](hermes-discord/config.yaml) is the Discord display fragment.
- [`minlib/`](minlib/): eight dependency-free custom elements (`bio-record`, `bio-timeline`, `bio-panel`, `bio-range`, `bio-forecast`, `bio-scale`, `bio-disclose`, `bio-consent`) plus a small utility stylesheet, for `<iframe>` and Discord Activity views of a personal model of human biology. The element set is the MinSet derived in research `bio-interface-minlib`. [`demo.html`](minlib/demo.html) shows them on synthetic data.

Research and education only; not medical advice.

## Install on a Hermes agent

```sh
cp hermes-discord/SOUL.md "$HERMES_HOME/SOUL.md"
cp -r hermes-discord/skills/embedded-languages "$HERMES_HOME/skills/"
# merge hermes-discord/config.yaml into $HERMES_HOME/config.yaml, then restart the gateway
```

## Check

```sh
python3 hermes-discord/skills/embedded-languages/test_grammar.py   # real messages and edge cases tokenise as the skill says
python3 minlib/check.py                                            # MinSet coverage, no outside loads, text-only DOM, headless render
```
