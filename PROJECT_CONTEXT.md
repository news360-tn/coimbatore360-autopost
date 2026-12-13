# coimbatore360-autopost - project context

Automatic Coimbatore-district news reels for the Instagram page **கோயம்புத்தூர் 360** (`@coimbatore360.official`, placeholder; hashtag `#Coimbatore360`;
`post_to` value in the Sheet: `Coimbatore 360`). A separate, fully independent copy of the Namakkal project `news360-autopost`:
own GitHub repository, own Google account / Sheet / Apps Script, own Instagram token, own Cloudinary account and own free API keys.
Namakkal 360 / Rasipuram 360 are never touched. Same file structure and function names as Namakkal, so Namakkal fixes can be
ported by diff. Everything runs on GitHub Actions; the Google Sheet (through the Apps Script bridge) is the working store.

**Status: not live** (no `LIVE` file, no `research_free/ENABLED`). See the owner setup checklist in `README.md`.

## How it works (end to end)

```
every 2 h    research_free.yml  collect news (newspaper sites incl. Dinamalar Coimbatore page, Google/Bing News, Coimbatore searches)
                                 -> open + check each article -> only Coimbatore-district news of today/yesterday
                                 -> queue by priority (research_free/archive/queue.json)
every 20 min write_stories.yml  write each queued news by priority (free LLM chain only) -> ONE AI image of the main scene
                                 (Cloudflare FLUX schnell -> NVIDIA FLUX -> paid FAL only if both fail) -> story saved in the Sheet
                                 -> starts posting at once
every 5 min  post.yml           checks (Coimbatore only, not stale, no duplicate, daily cap 50; posts at once) -> reel (reel/reel4.py,
                                 Valluvar voice) -> Instagram (one page, no collab)
daily        insights.yml       Instagram insights -> learned topic weights (writer priority)
```

## Rules the owner decided (keep them)

| Area | Rule |
|---|---|
| News scope | Only Coimbatore-district news, published today or yesterday (Coimbatore city, Pollachi, Mettupalayam, Sulur, Annur, Valparai, Kinathukadavu, Madukkarai, Perur, Thondamuthur, Anaimalai, Karamadai ...). Tiruppur, Nilgiris, Erode, Palakkad and every other district are not ours, even when close. "Avinashi Road" is a Coimbatore city road: a headline that also names a Coimbatore place is ours |
| One page | Only கோயம்புத்தூர் 360. No second page, no collaborator, no Rasipuram routing |
| Priority | owner 27 Nov: by this page's Instagram views per topic (research_free/learned.json); urgent = an upcoming power cut (first) or a topic whose reels often pass 10,000 views (1 in 5) |
| Never miss news | Everything eligible is queued and written; duplicates and other-district news are skipped; nothing eligible is dropped |
| Daily cap | owner 27 Nov: 30 news a day per page on Instagram, Facebook and YouTube each (IST day; rasipalan / gold rate extra); after 30 only urgent news |
| YouTube hashtags | owner 28 Nov: 40 hashtags on every YouTube Short (YouTube allows 60) - 25 for the video (from its own keyword line; sensitive news gets general tags only), 5 for the page, 5 for the district, 5 for the area of the news (poster/yt_hashtags.py). The first line stays `#<Page> #TamilNews #Shorts`; title, hidden Tags, Instagram and Facebook are not changed. Switch off: config.json `"youtube_hashtags": false` |
| Add news (backend) | owner 28 Nov: a news typed in the News360 Backend ("Add news": content, extra details, follow-up of an earlier post, link, picture, note with extra instructions) is taken within 5-10 minutes (research_free/backend_news.py, backend_news.yml), written by the usual writer chain, and posted on Instagram, Facebook and YouTube through every usual check. Only the logins in the store setting DASH_POSTERS may add news. A follow-up is never held as a duplicate of the news it continues; the owner's own words are not fact-checked against a link |
| Campaigns (backend) | owner 28 Nov: a sponsor's ad in the bottom space of news reels, added in the News360 Backend ("Campaigns": sponsor, title, message, picture, pages, start / end date, every news or a number a day or a number in total, normal / priority / all news, notes). A SAMPLE reel is made first (poster/promo.py samples, promo.yml) and shown in the backend; the ad reaches posted reels ONLY after the owner presses Approve there. Reject, or Retry sample with points. A second source beside the Google Form promotions; caption says "Sponsored: name" |
| Posting time | owner 27 Nov: 06:00-22:00 IST every reel posts as soon as it is ready; 22:00-06:00 only urgent news. News is collected every 2 hours |
| Errors and blocks | owner 27 Nov: after an error 5 tries 10 minutes apart, then 1 try 1 hour later, then Hold - never retried at once; a temporary block waits the time the platform states, else 2 hours (owner 28 Nov: a Facebook block with no stated time waits 24 hours - retrying every 2 hours kept five pages blocked). No manual work for the owner (config.json owner_emails false) |
| Format | Reel only (no carousel) |
| Voice | **Valluvar only** (free edge-tts `ta-IN-ValluvarNeural`). Google voices are never used, even if a Google key exists |
| Follow line | Spoken: மேலும் செய்திகளுக்கு கோயம்புத்தூர் த்ரீ சிக்ஸ்டி பக்கத்தை பின்தொடருங்கள். Caption: கோயம்புத்தூர் செய்திகளைத் தவறவிடாமல் இருக்க Save செய்து Follow செய்யுங்கள் 📌 |
| Images | ONE new photo-realistic AI image per reel (main scene of THIS news, no text/logos); the reel uses different camera moves / crops of it. Free first: Cloudflare FLUX schnell -> NVIDIA FLUX; paid FAL `flux/schnell` -> `flux/dev` only as the last fallback. Picture check (free Gemini) as in Namakkal |
| Writing | Free LLM chain only; Claude backup OFF (`CLAUDE_MAX_CALLS=0`, no `ANTHROPIC_API_KEY`) |
| Reel language | Formal news Tamil, no slang; everyday Tamil Nadu words in voice, subtitles and cards (பஸ், டூவீலர், போலீசார், கலெக்டர் ...); dates always with the month |
| Website | Off for now (later). `poster/website.py` does nothing without `WEBSITE_INGEST_KEY`; workflows do not pass it |
| Separation | Own accounts and keys, so Namakkal's free API limits are never used; bridge e-mails tagged `COIMBATORE360` |
| Privacy | Personal project; bot commits as `news360-bot`; no office account, office email or Claude lines in commits |

## Main files

| Path | What |
|---|---|
| `research_free/collect.py`, `allnews.py`, `sources.py` | collection, Coimbatore district checks, queue, writer, image |
| `research_free/rules.md`, `examples.json`, `names.py` | writing rules and spoken-word fixes |
| `poster/post.py` | posting checks, prime time, daily cap, Instagram publishing |
| `poster/freshness.py` | stale / duplicate / power-cut timing rules |
| `poster/config.json` | voice (Valluvar), prime time, design switches |
| `reel/reel4.py` | reel renderer (one image, camera moves, voice, opening, dates) |
| `apps_script/Code.gs` | Google Sheet bridge for the Coimbatore 360 account (set the `..._HERE` values; redeploy after changes) |
| `tests/test_regressions.py` | regression tests (run before every push) |

## Sheet bridge (apps_script/Code.gs)

- Page key `coimbatore`, label `கோயம்புத்தூர் 360`, `post_to` `Coimbatore 360`, token property `IG_TOKEN_COIMBATORE` (refreshed weekly).
- Columns: same 31 as Namakkal; column 25 `spare_link` (unused), column 26 `coimbatore_link` (carousel link, unused while reel only),
  27 `reel_link`.
- GET actions: `queue`, `posted_rows`, `token`, `voice`, `recent`, `ping`, `autoPending`.
  POST actions: `posted`, `error`, `addStories`, `archiveNews`, `reoffer`, `setImages`, `repost`.
- E-mail subjects: `COIMBATORE360 STORY`, `COIMBATORE360 REEL`, `[COIMBATORE360 IMAGES NEEDED]` ...

## Secrets (GitHub -> Settings -> Secrets -> Actions; values never in the repo)

BRIDGE_URL, BRIDGE_KEY, GEMINI_API_KEY, GROQ_API_KEY, NVIDIA_API_KEY, CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID,
CLOUDINARY_CLOUD, CLOUDINARY_PRESET; optional MISTRAL_API_KEY, OPENROUTER_API_KEY, GH_MODELS_TOKEN, FAL_KEY (paid image fallback).
Not used: ANTHROPIC_API_KEY, GOOGLE_TTS_API_KEY, WEBSITE_INGEST_KEY. Local copies live only in `.env` (git-ignored).

## Run and check

```
python3 -m unittest discover -s tests        # regression tests (also run by tests.yml on every code push)
python3 tools/repost.py RN-158               # (Actions: repost) post a reel again after it was removed from Instagram
```

## Recent changes
<!-- recent-changes:start (updated automatically by .github/workflows/context.yml - do not edit by hand) -->
| Date | Commit | Change |
|---|---|---|
| 2026-12-13 | `5c0623a` | Power cut refused as duplicate only by the same article or same day + areas (Tirupur கரடிவாவி 13 Dec) |
| 2026-12-13 | `6708a7e` | stories shared / Instagram pause |
| 2026-12-13 | `2c3edb3` | stories shared / Instagram pause |
| 2026-12-13 | `0ba593b` | Bridge timeout/500 retried once, never crashes the run; English words in the voice written in Tamil letters (english_in_voice) |
| 2026-12-13 | `d707c28` | அருகே rule: bigger place first (rules.md + validator), owner 13 Dec viewer comment |
| 2026-12-13 | `22c1cf1` | powercut: notices written |
| 2026-12-13 | `2947671` | stories shared / Instagram pause |
| 2026-12-13 | `4e31130` | stories shared / Instagram pause |
| 2026-12-13 | `4c154f9` | Source link on every post: Facebook link in the post text (first comments off), Instagram link never dropped |
| 2026-12-13 | `b48d3e4` | stories shared / Instagram pause |
| 2026-12-13 | `dd2b116` | Party names (owner 13 Dec 10:05): said as ONE word in the voice (திமுக, அதிமுக, தவெக, பாஜக ... - was 'தி மு க'); English-letter ones stay letter by letter (இ பி எஸ், சி பி எம்); one undotted form on screen, headline and caption (தி.மு.க. / அ.இ.அ.தி.மு.க. -> திமுக / அதிமுக, cut பா.ஜ. -> பாஜக); மா.கம்யூ. / இ.கம்யூ. -> மார்க்சிஸ்ட் / இந்திய கம்யூனிஸ்ட் (screen: சிபிஎம் / சிபிஐ); rules.md, writer autofix and stories written earlier |
| 2026-12-13 | `e392e15` | stories shared / Instagram pause |
| 2026-12-13 | `5e9e1f6` | Voice numbers (owner 13 Dec, Tirupur RN-717 'same words heard again and again'): phone / landline / toll-free / 6+ digit codes read digit by digit; clock minutes 'இரண்டு மணி இரண்டு நிமிடம்' (was 'இரண்டு இரண்டு'); two-digit decimals as a number (7.44 -> ஏழு புள்ளி நாற்பத்து நான்கு); a failed voice try never leaves an old line; contact numbers stay in the caption (rules.md + validator) |
| 2026-12-13 | `ae970cd` | stories shared / Instagram pause |
| 2026-12-13 | `9917e93` | stories shared / Instagram pause |
| 2026-12-13 | `d9bd4e9` | powercut: notices written |
| 2026-12-13 | `5e8988e` | stories shared / Instagram pause |
| 2026-12-13 | `11b75bb` | stories shared / Instagram pause |
| 2026-12-13 | `6eddb7f` | stories shared / Instagram pause |
| 2026-12-13 | `050db6a` | Captions like Kovai Minnal (owner 13 Dec): news body, English search line, the page's 5 tags from reach.hashtag_profiles (page tag last), then the 📰 Source line; no 🔎 keyword line (hashtag_rule null, keywords false) |
| 2026-12-13 | `c639cba` | goldrate posted |
| 2026-12-13 | `fa2366c` | stories shared / Instagram pause |
| 2026-12-13 | `16b3ec3` | AI Illustration label (owner 13 Dec 09:34/09:36): back to its original size and look on every reel with an AI picture (the night's small style undone, same place); the carousel's slides and cover now carry it too when their picture is AI-made |
| 2026-12-13 | `edf0303` | stories shared / Instagram pause |
| 2026-12-13 | `ca77dbc` | Reels 40-60 s enforced (owner 13 Dec: Erode RN-723/724, Karur RN-542, Trichy RN-465 posted at 58-64 words): a voice script short of the 40-60 s rule is held and autofix rewrites it; the 66-word minimum asks only what the article has (a short notice is never padded) |
| 2026-12-13 | `ce81e0f` | stories shared / Instagram pause |
| 2026-12-13 | `4706b60` | Power cuts: a month / weekday / date word is never a place - two cuts on the same day in different areas are two news (owner 13 Dec: Tirupur கரடிவாவி 14 Dec was refused 3 times as a duplicate of உடுமலை 14 Dec; the only shared word was டிசம்பர்) |
| 2026-12-13 | `4ea4ad0` | stories shared / Instagram pause |
| 2026-12-13 | `554cf09` | powercut: notices written |
| 2026-12-13 | `93c08cb` | stories shared / Instagram pause |
<!-- recent-changes:end -->
