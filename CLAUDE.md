# Daily cards — project brief

Personal phone app (PWA) to replace mindless scrolling (Twitter, YouTube Shorts, checking mail/WhatsApp) in short gaps: between gym sets, waiting, etc. Owner: Abdurrahman. Built for himself first; may grow later.

## Non-negotiable rules
- **No AI-generated content. Ever.** Every card is verbatim text from a named, trusted source, with the source shown on the card. Code may only clean (markup, page markers, footnote numbers) and split text by rule. Never summarise, translate, paraphrase or "fill in" content.
- **Islamic content: Sunni, athari, traditional only.** Use only books on the whitelist below. Hadith cards show the collection, number and grading, and link to sunnah.com. Don't add any Islamic source without the owner approving it.
- **Copyrighted sources (YouTube, blogs, newsletters) are link cards only**: title, the publisher's own short description, link. Never copy their content.
- **Finite by design**: 12 cards per session, then a "That's the set" screen. Optional "+6 more". Never an endless feed.
- Owner reads Arabic at an intermediate level: Arabic texts stay in the original Arabic (tap a word → save it / look it up).

## App mechanics (added after looking at comparable scroll-replacement/card apps)
- **Streak**: a day counts once a full 12-card session is finished (the "That's the set" screen), tracked in `S.streak:{n,last}` (localStorage key `dc`). Shown in the header when ≥1 and the streak isn't stale (`streakDisplay()` in index.html). Breaks if a day is skipped — no grace period, no notifications (static PWA, no backend to schedule them).
- **Save card**: any text card (not links, which already have "Read later") can be bookmarked whole — title, paragraphs, source — via the same tap-to-reveal button pattern as the translation/answer toggle. Lives in Saved → Cards, alongside the existing saved words and read-later links.
- **Text size**: A−/A+ in the Mix tab scales card body text (`--fs` CSS var, stored as `S.fs`, 0.85–1.3). Mix doubles as the settings screen (source toggles + weighting already lived there).
- **Swipe to advance**: on a card already scrolled to its end, swiping up triggers the same action as tapping Next — doesn't fire on a mid-scroll swipe, so it can't skip a card the owner hasn't finished reading.
- **Reading time**: shown on every card (`~N min`, word count ÷ 200wpm English / 90wpm Arabic), computed client-side in `render()`, no new data field needed.
- **Puzzle self-check**: after revealing a puzzle's answer, "Got it" / "Needed the answer" records to `S.prate[sid:i]` (1 or -1); Mix shows a solved/needed-help count per puzzle source. Purely a self-report, not graded — there's nothing to grade against without AI.
- **Saved-word review**: saved words carry `conf` (0 new, 1 still learning, 2 know it) and `rd` (last-reviewed timestamp), set by "Know it"/"Still learning" buttons in Saved → Words. The list re-sorts least-confident-and-longest-unreviewed first, so saving a word and never opening Saved again still surfaces it for review ahead of ones already marked known.

## Layout
```
app/                    static PWA, served by GitHub Pages
  index.html            the whole app (HTML/CSS/JS, no framework)
  manifest.webmanifest, icon-*.png
  data/manifest.json    list of sources: id, cat, lang, title, author, url, src, count, shards
  data/<id>-<n>.json    card shards, 250 cards each
  data/links.json       link cards, written nightly
scripts/
  build_cards.py        books → card shards (run by hand when book sources change)
  fetch_links.py        nightly: YouTube/RSS/Wikipedia → app/data/links.json
  feeds.json            link-card sources (edit this to add/remove channels and feeds)
.github/workflows/nightly.yml   04:17 Saudi time: fetch links, commit, deploy to Pages
```
Repo is PUBLIC (free Actions minutes and Pages). Nothing private lives in it; reading progress is in the phone's localStorage.

## Card format (data/<id>-<n>.json)
`{"t": title, "p": [paragraphs], "r": "location/ref", "u": optional link, "g": group index, "pi": part, "pn": parts, "x": 1 if excerpt, "e": optional real verbatim English translation (tap "Show English translation" to reveal; hadith only, from a named translator, never AI-generated), "a": optional answer (tap "Show answer" to reveal; puzzles only, from the same book's own answer key, never AI-generated)}`
Long items are split into parts (Arabic ≈110 words, English ≈190 per card, fiction ≈500 words/card and never split at all under ~1000 words total) and read as a serial; progress per source is `S.pos[id]` in localStorage key `dc`.
Arabic cards (any `lang: "ar"` source) already support tap-a-word → save it or look it up (Almaany/Wiktionary) — see `wordSheet()` in index.html. No full translation exists or is added for fawaid/sayd/wabil/siyar (checked: no free/public-domain English edition of these books exists anywhere, including Shamela — all English editions are modern copyrighted commercial translations), so word-lookup is the only reading aid for those. Hadith (bukhari/muslim/nawawi) does have a real public-domain English translation (fawazahmed0/hadith-api eng-* editions, Unlicense), so those cards additionally carry a full `"e"` field.

## Link card format (data/links.json)
`{"t","u","src","cat","d"(date),"x"(description)}`; Wikipedia items also carry `"p"` (paragraphs) and `"lic"`.

## Categories (CAT in index.html: name, colour, base weight)
fawaid 3 · salaf 2 · hadith 2 · discipline 2 · stories 2 · history 1 · business 1 · training 1 · puzzles 1 · curio 1

## Current sources
| id | Category | Source | Upstream |
|---|---|---|---|
| fawaid | fawaid | al-Fawaid, Ibn al-Qayyim | OpenITI 0775AH … Fawaid.Shamela0006832-ara1 |
| wabil | fawaid | al-Wabil as-Sayyib, Ibn al-Qayyim | OpenITI 0775AH … WabilSayyib.Shamela0000216-ara1 |
| sayd | fawaid | Sayd al-Khatir, Ibn al-Jawzi | OpenITI 0600AH … SaydKhatir.Shamela0012028-ara1 |
| siyar | salaf | Siyar A'lam an-Nubala', adh-Dhahabi | OpenITI 0750AH … SiyarAclamNubala.JK000151-ara1 (chain-heavy paragraphs skipped, max 6 parts per biography) |
| bukhari, muslim, nawawi | hadith | Sahih al-Bukhari, Sahih Muslim, 40 Nawawi | github.com/fawazahmed0/hadith-api editions/ara-*.min.json (only full-isnad narrations that mention the Prophet ﷺ) + editions/eng-*.min.json (named-translator English, e.g. Muhsin Khan for Bukhari; Unlicense/public domain) matched by arabicnumber, stored as card field `"e"` |
| meditations, enchiridion, seneca | discipline | Marcus Aurelius, Epictetus, Seneca's Dialogues | Standard Ebooks repos (public domain) |
| chekhov, ohenry | stories | Chekhov, O. Henry short fiction | Standard Ebooks repos |
| vanloon | history | The Story of Mankind, Hendrik van Loon | Project Gutenberg #46399 (public domain); chapters located by matching the book's own table of contents against the body text |
| ibnbattuta | history | The Travels of Ibn Battuta (selections), tr. Samuel Lee 1829 | franpritchett.com transcription of Lee's public-domain translation; abridged selections only, not the complete travels; bracketed place-name glosses are the transcriber's |
| dudeney | puzzles | Amusements in Mathematics, Henry Dudeney | Project Gutenberg #16713 (public domain); each card is one puzzle with its own real answer (field `"a"`) from the book's own solutions section; puzzles needing a diagram/figure are excluded (text-only cards) |
| links | business | Alex Hormozi, School of Hard Knocks (YouTube, Shorts filtered out) | feeds.json |
| links | curio | Wikipedia featured article of the day | Wikimedia feed API, CC BY-SA (not always historical — e.g. a species or a video game — so it's kept out of the `history` category, which is reserved for the narrative history books) |

Approved Islamic whitelist (can be added when an open text is found): Sifat as-Safwah (Ibn al-Jawzi), al-Bidayah wan-Nihayah (Ibn Kathir), Jami' al-Ulum wal-Hikam (Ibn Rajab), Riyad as-Salihin (an-Nawawi), Tafsir as-Sa'di, Qur'an.

Wanted but not yet added: training (lifting, MMA, BJJ) sources — ask the owner which channels/sites he trusts; only add names he gives.

## How to make common changes
- **Add/remove a YouTube channel or RSS feed**: edit `scripts/feeds.json` (`youtube: [{handle, name, cat}]`, `rss: [{url, name, cat}]`), commit, push, run the workflow. Check the Actions log for "could not resolve".
- **Add a book**: fetch the text into `src/` (gitignored), add an `emit(...)` call in `build_cards.py` with a splitting rule, run `python scripts/build_cards.py src app`, spot-check a few cards, commit `app/data`. Arabic texts from OpenITI: `https://raw.githubusercontent.com/OpenITI/<century>AH/master/data/<author>/<book>/<file>-ara1`. English: clone `https://github.com/standardebooks/<repo>`.
- **Rebuild everything from scratch**: download the files in the table into `src/ara/{fawaid,sayd,wabil,siyar}.txt`, `src/hadith/{bukhari,muslim,nawawi}.json` + `src/hadith/eng-{bukhari,muslim,nawawi}.json`, `src/se/<standard-ebooks-repo>/`, `src/history/vanloon.txt` (Gutenberg #46399 plain text), `src/history/ibnbattuta/*.html` (the 10 chapter pages from franpritchett.com), `src/puzzles/dudeney.txt` (Gutenberg #16713 plain text), then run the build script. Shard order is fixed (seeded shuffles), so the phone's progress stays valid as long as a source's cards don't change; if they do, warn the owner that progress for that source resets.
- **Fiction junk filtering**: Standard Ebooks "Short Fiction" collections can include non-fiction pieces (tributes, journalism) alongside real stories. Checked by hand once; current exclude list is `NONFICTION_TITLES` in build_cards.py (currently just O. Henry's "Bill Nye", a eulogy for a real person, not a story). If the owner flags another non-story card, verify its content and add its exact title to that set.
- **Adding more history books or puzzle books**: same pattern as `van_loon()`/`ibn_battuta()`/`dudeney()` in build_cards.py — only public-domain or openly-licensed sources, never AI-generated summaries or AI-invented puzzles. Puzzles needing a diagram we don't have must stay excluded (see `VISUAL` regex in `dudeney()`); check any new puzzle book for the same issue.
- **Change session length / mix**: `PER`, `EXTRA` and `CAT` weights at the top of the script in `index.html`. Link cards: at most 2 per session, at positions 5 and 10.
- **New category**: add it to `CAT` in index.html (name, colour, weight) and use the same key in the builder or feeds.json.

## Checks before pushing
- Open `app/index.html` through a local server (`python3 -m http.server -d app`) at phone width (390px): cards load, Arabic is right-to-left, every card shows its source, no console errors.
- Data files contain no U+FFFD replacement characters.
- Keep it a single static page: no build step, no backend, no tracking.
