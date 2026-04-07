# Vector RWA — Investor Pitch Deck

- **`vector-rwa-pitch.pptx`** — 12 core slides + 2 appendix slides (Larry elevator pitch + Circle/Jupiter outreach). Speaker notes on every slide.
- **`generate_deck.py`** — Regenerates the deck (edit content here). Visual system: dark canvas, cyan top rail, violet/cyan glow orbs, geometric accents, comparison tables (friction + borrower math), Strata-style roadmap cards, bordered appendix panels.

The original HTML prototype is unchanged (`../index.html`).

## Regenerate

```bash
cd pitch-deck
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python generate_deck.py
```
