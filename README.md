# Coimbatore 360 – கோயம்புத்தூர் 360 auto-posting


> **Whole Coimbatore district** (`CITY_ONLY: "0"` in the workflows): Pollachi, Mettupalayam, Sulur, Annur, Valparai ... are ours too.

Automatic Coimbatore-district news reels for the Instagram page **கோயம்புத்தூர் 360** (`@coimbatore360.official`, hashtag `#Coimbatore360`).
This is a separate copy of the Namakkal project (`news360-autopost`): its own GitHub repository, its own Google account,
Sheet and Apps Script, its own Instagram token, Cloudinary account and free API keys. Nothing here touches Namakkal 360.
Everything runs on GitHub Actions; the Google Sheet (through the Apps Script bridge) is the working store.
Owner rules, main files and recent changes: see `PROJECT_CONTEXT.md`.

**Status: live** (the `LIVE` file is present and posting runs on GitHub Actions; checked 26 Dec 2026).

## How a story gets from news to Instagram

```
pick.yml (6 rounds a day) + powercut.yml (every 30 min) -> Google Sheet -> post.yml (every 5 min) -> Instagram (+ Facebook, YouTube)
      ^
insights.yml (daily) -> topic weights for the pick
```

1. **Collect and write** (`.github/workflows/pick.yml`, 00:15 / 04:15 / 08:15 / 12:15 / 16:15 / 20:15 IST, `research_free/pick.py` and `collect.py`).
   Searches newspaper pages and Google/Bing News, keeps only **Coimbatore-district** news of today or yesterday, removes duplicates and
   writes the round's best news at once (`PICK_ROUND_TOP`, 24 a day): Tamil headline, caption and reel script with free models first (paid
   Claude Haiku only when all of them failed), and up to 3 AI pictures (free services first, paid FAL only when all fail).
2. **Power cuts** (`powercut.yml`, every 30 minutes, 05:15-22:15 IST): written and posted before every other news.
3. **Post** (`post.yml`, every 5 minutes, `poster/post.py`).
   - `check`: skips stories that are on hold, stale (`poster/freshness.py`), not Coimbatore-district news, or duplicates. At most 24 normal news
     a day (`DAILY_CAP`; 25 with a must / viral topic, `DAILY_MAX`), spread over the day by `time_shape` in `poster/config.json`, 15 minutes apart.
     Power cuts are outside the count. A watchdog restarts jobs that GitHub skipped.
   - `run`: builds the reel (at most 45 seconds, voice **Valluvar**, free edge-tts), runs the checks (`poster/verify.py`) and publishes through
     the bridge. Low-view kinds of news go out together as one carousel. Finished media is kept in `poster/prebuilt/`.
   - Facebook and YouTube: at most 10 posts a day each - power cuts, rasipalan, the morning gold rate and important news.
4. **Daily**: `rasipalan.yml` (from 05:00 IST), `goldrate.yml` (from 09:40 IST), `insights.yml` (02:10 IST, Instagram views become topic weights).
5. **By hand**: `research_free.yml` with `manual_url` writes and posts one article link; `write_stories.yml` has no schedule either.

Website: `poster/website.py` sends a posted story only when the secret `WEBSITE_INGEST_KEY` is set (`post.yml` passes it).

## Switches

| Switch | Effect |
|---|---|
| `research_free/ENABLED` (Actions -> **collect-switch** -> `pause` / `start`) | Automatic collecting and writing on/off. Posting continues |
| `LIVE` file in the repository root | Scheduled posting to Instagram only happens while it exists. Remove it to stop posting |
| Manual run of **Post stories** | Test only by default (`dry_run`); `prebuild` makes every waiting reel now without posting |
| Repository variable `PAUSED` = `true` | Full stop of posting too |

While collecting is paused you can e-mail a story yourself (subject `COIMBATORE360 STORY`, JSON in the body, one image attached) -
see `docs/manual_story_prompt.md`. Posting always runs the duplicate check and the source fact gate first.
All bridge e-mails use the tag **COIMBATORE360** (not NEWS360), so the Namakkal bridge never reads Coimbatore mails.

Repair tools (Actions, run by hand): **repost** (post a removed reel again), **reoffer-stories**, **rewrite**, **audit**,
**website-backfill** (does nothing without `WEBSITE_INGEST_KEY`).

## Owner setup checklist (done - kept for a new page)

1. **Instagram**: create the page (professional / creator account, handle e.g. `coimbatore360.official`), connect it to a Meta developer
   app with Instagram API, and make a long-lived token for it.
2. **New Google account** for Coimbatore 360 (not the Namakkal Gmail). In it:
   - new Google Sheet "Coimbatore 360 Log" with tab `News` and the same 31 columns as Namakkal, where column Y (25) is
     `spare_link` (unused) and column Z (26) is `coimbatore_link`;
   - new Drive folder "Coimbatore 360";
   - new Apps Script project with `apps_script/Code.gs`; set at the top `SHEET_ID`, `ROOT_FOLDER_ID`, `OWNER_EMAIL`,
     `CLOUD_NAME`, `UPLOAD_PRESET` (all marked `..._HERE`);
   - Script properties: `IG_TOKEN_COIMBATORE` (the Instagram token), optional `ALLOWED_SENDERS`; run `setup` once
     (creates `BRIDGE_KEY`, the 5-minute mail trigger and the weekly token refresh); deploy as a web app
     (Execute as: me, Who has access: anyone) and copy its URL.
3. **New free API keys** under the new account, so Namakkal's free limits are never used up: Gemini, Groq, Cloudflare
   Workers AI (token + account id), NVIDIA, and optionally Mistral, OpenRouter, GitHub Models token. FAL key only as the
   paid image fallback (optional).
4. **Cloudinary**: new free account; create an unsigned upload preset; note the cloud name and preset.
5. **GitHub**: new **public** repository (free Actions minutes) with this folder's content.
6. **Secrets** (Settings -> Secrets and variables -> Actions):
   `BRIDGE_URL`, `BRIDGE_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `NVIDIA_API_KEY`, `CLOUDFLARE_API_TOKEN`,
   `CLOUDFLARE_ACCOUNT_ID`, `CLOUDINARY_CLOUD`, `CLOUDINARY_PRESET`, optional `MISTRAL_API_KEY`, `OPENROUTER_API_KEY`,
   `GH_MODELS_TOKEN`, `FAL_KEY`, `ANTHROPIC_API_KEY`, `WEBSITE_INGEST_KEY`. Not used here: `GOOGLE_TTS_API_KEY`.
   Local copies live only in `.env` (git-ignored).
7. Test: Actions -> **ig-probe**, then **Post stories** with `dry_run` on.
8. **Go live**: add an (empty) `LIVE` file to the repository root, then Actions -> **collect-switch** -> `start`.

## Updating the Apps Script (after every change to `apps_script/Code.gs`)
1. Open the Apps Script project (Coimbatore 360 Google account), replace the code with `apps_script/Code.gs`, keep your values
   for `SHEET_ID`, `ROOT_FOLDER_ID`, `OWNER_EMAIL`, `CLOUD_NAME`, `UPLOAD_PRESET`, save.
2. Run the function `setup` once (asks for Gmail permission; creates the 5-minute mail trigger and the weekly token refresh).
3. Deploy -> Manage deployments -> pencil -> Version: New version -> Deploy (the web app URL stays the same).

## Tests

```
python3 -m unittest discover -s tests        # regression tests (also run by tests.yml on every code push)
```
