# Daily cards

A finite reading feed to replace scrolling. 12 cards per session, then done. Every card is text from a named source; nothing is AI-written.

## Sources

| Section | Source | Shown as |
|---|---|---|
| Fawaid | al-Fawaid, al-Wabil as-Sayyib (Ibn al-Qayyim); Sayd al-Khatir (Ibn al-Jawzi) — OpenITI | Full Arabic text |
| Salaf | Siyar A'lam an-Nubala' (adh-Dhahabi) — OpenITI | Excerpts: chain-heavy paragraphs skipped, up to 6 parts per biography |
| Hadith | Sahih al-Bukhari, Sahih Muslim, al-Arba'un an-Nawawiyya — fawazahmed0/hadith-api | Full Arabic text, complete-chain narrations only, link to sunnah.com, tap to reveal a real named-translator English translation |
| Discipline | Meditations, Enchiridion, Seneca's Dialogues — Standard Ebooks | Full text |
| Stories | Chekhov, O. Henry — Standard Ebooks | Serialised in ~500-word parts (never split under ~1000 words); known non-fiction pieces excluded |
| Business | Alex Hormozi, School of Hard Knocks (YouTube, Shorts filtered out) | Link cards → Read later |
| History | The Story of Mankind (van Loon), The Travels of Ibn Battuta (selections, tr. Lee 1829) | Narrative books serialised like fiction |
| Puzzles | Amusements in Mathematics (Henry Dudeney) — Project Gutenberg | One puzzle per card, tap to reveal the book's own answer, then mark "Got it" / "Needed the answer" |
| Curiosities | Wikipedia featured article of the day | Summary text, CC BY-SA — split out from History since it isn't always historical |

## Setup (GitHub Pages, free)

1. Create a **private or public** repo, push this folder to `main`.
2. Settings → Pages → Source: **GitHub Actions**.
3. Actions → "Nightly links and deploy" → Run workflow.
4. Open the Pages URL on your phone → Share → **Add to Home Screen**.

Runs nightly at 04:17 Saudi time: pulls new videos/articles into `app/data/links.json` and redeploys.

## Adding link sources

Edit `scripts/feeds.json`:

```json
"youtube": [{"handle": "@ChannelHandle", "name": "Display name", "cat": "training"}],
"rss":     [{"url": "https://example.com/feed.xml", "name": "Site", "cat": "business"}]
```

Categories: `business`, `training`, `history`, `curio`. Check the Actions log after the first run: an unresolved handle is logged as `could not resolve`.

## Rebuilding the book cards

```bash
# fetch sources (OpenITI, hadith-api, Standard Ebooks) into src/, then:
python scripts/build_cards.py src app
```

Splitting is rule-based: section headings, biography markers, paragraphs, ~110 words per Arabic card, ~190 per English card, ~500 per fiction card (never split under ~1000 words total). Cleanup removes only markup, page markers and footnote numbers.

## Notes

- Progress, saved words, saved cards and read-later live in the phone browser's local storage. Clearing site data resets them.
- Tap any Arabic word: save it or look it up on Almaany / Wiktionary. Tap "Save card" to keep the whole card (any language) in Saved → Cards.
- More / Less on a card shifts that section's share of future sessions. Mix tab toggles sources and also sets text size.
- A streak shows in the header once you've finished a full 12-card session; it resets if a day is skipped.
- On a card you've scrolled to the end of, swipe up to advance (same as tapping Next).
- Every card shows a `~N min` read estimate. Saved words can be marked "Know it" / "Still learning"; the list resurfaces unrated and still-learning words first.
