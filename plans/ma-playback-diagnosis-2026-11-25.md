# Music Assistant playback failure — diagnosis (2026-11-25)

## Verdict: FIXED and retest-verified

**Root cause:** YouTube rolled a new web player, and the yt-dlp version baked into the Music Assistant container (2026.10.26) can no longer solve its JavaScript challenges. With signature/n-challenge solving broken, yt-dlp returned **zero audio formats for every track**, so Music Assistant skipped every item as unplayable and ha-play timed out waiting for playback that could never start. Nothing changed locally — both containers had been up 13 days; this was a YouTube-side change breaking a month-old yt-dlp.

## Symptom reproduction (bot-independent)

`~/bin/ha-play "jazz" "garage" --volume 5` on server-1050 → `{"status": "error", "error": "play failed: timed out"}`, exit 1. Same as the gauntlet T6 failure earlier today.

## Log evidence (MusicAssistant container, 2026-11-25 10:34 ET)

For every track attempted (Rob Araujo – Nineteen, Dave Brubeck – Take Five, Miles Davis – So What, Duke Ellington – Take the A Train, Thelonious Monk – 'Round Midnight, Coltrane – My Favorite Things):

- `[jsc] Error solving 2 challenge requests using "deno" provider: TypeError: a.addOnDisposeCallback is not a function`
- `Signature solving failed` / `n challenge solving failed` (player `b485e332`)
- `Only images are available for download` → `ERROR: Requested format is not available`
- MA: `Skipping unplayable item … Unable to retrieve streamdetails`
- MA: `player_queues/play_media: No playable item found to start playback`

The garage entity loading "So What" metadata but staying idle fits exactly: metadata/search worked, stream resolution failed, playback never began. The single HTTP 500 seen during the gauntlet is consistent with MA's webserver erroring on the failed play call.

## Ruled out

- **YouTube Music auth/cookies:** no 401/403 auth errors anywhere; search, playlist resolution, and metadata all worked throughout. Not expired cookies.
- **Home Assistant:** REST healthy, entity states sane, stop command worked. The volume-0 idle state is the known Cast-blip silence automation parking the speaker — expected, not the bug.
- **Garage speaker / Cast layer:** the same speaker played immediately once streams resolved; no control test needed.
- **MA core wedged:** MA was responsive and correctly reporting unplayable items; CPU spike (~27%) was the retry storm, not a hang.

## Fix applied (server-side)

1. Upgraded yt-dlp inside the running MusicAssistant container:
   `uv pip install -U yt-dlp` → **2026.10.26 → 2026.11.23** (yt-dlp-ejs stayed 0.8.0, already current; bgutil PO plugin 2.0.2 unchanged).
2. `docker restart MusicAssistant` — required because MA imports yt_dlp in-process. Proof it was required: the first retest after the upgrade but before the restart still timed out; after the restart it worked.

No containers were recreated; no config changed; HA untouched.

## Retest (garage only, volume 5, per discipline)

- `ha-play "jazz" "garage" --volume 5` → `status: ok` in ~12s (vs ~26s timeout), playlist "25 Greatest Jazz Songs", `genre_matched: true`.
- HA state check: `media_player.garage_speaker_2` = **playing**, "Take Five" — The Dave Brubeck Quartet (the same track that failed at 10:34).
- MA log for the attempt: clean `Start Queue Flow stream for Queue Garage speaker`, zero format/challenge errors.
- Stopped via HA media_stop; confirmed state back to **idle**.

**the operator's hands: not needed.** No re-auth, no cookies to re-supply.

## Residual risks / recommendations

1. **The yt-dlp fix lives in the running container's venv only.** If the MusicAssistant container is ever rebuilt from its current image (ghcr.io/music-assistant/server:latest, ~3 weeks old, ships yt-dlp 2026.10.26), playback re-breaks until either the image is updated or the in-place upgrade is repeated. After any future MA rebuild/update, re-verify with one garage play.
2. **PO token version mismatch remains** (non-blocking today, same as the Nov 7 finding): bgutil plugin **2.0.2** inside MA vs `ytmusic-po-token-server` image pinned at **1.2.1** (15 months old); yt-dlp logs "Plugin and HTTP server major versions are mismatched" on every call. Playback works despite it, but this is the most likely *next* breakage if YouTube tightens PO-token enforcement. Recommend updating the po-token-server image to a 2.x release at a convenient time, via the proper container-rebuild path (no rebuild_container helper was found on unraid or server-1050 during this diagnosis, so it was left untouched rather than recreated with raw docker run).
3. Garage volume read 0.3 during the test despite `--volume 5` — the known Cast-blip restore-automation side effect from Nov 24, unrelated to this failure.
