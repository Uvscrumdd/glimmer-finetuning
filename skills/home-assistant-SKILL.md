---
name: home-assistant
description: "Control the operator's Home Assistant / Music Assistant on unraid from server-1050: play music on the Google Home speakers by room or zone. Use when the operator asks to play music, a song, or an artist on a speaker, in a room, or on the lower/upper floor. Searches YouTube Music via Music Assistant and plays the top track."
version: 1.2.1
author: Muse
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Home Assistant, Music Assistant, Music, Speakers, Cast]
    related_skills: [vm-browser]
---

# Home Assistant — Play Music on Speakers

Control the operator's Home Assistant (on unraid) and Music Assistant from server-1050.
Home Assistant is at `http://<lan-ip>:8123`. Auth uses a long-lived
access token stored at `~/.<credential-file>` (chmod 600, owner-only). Never print the
token, never copy it into chat, memory, or any file other than `~/.<credential-file>`.
It is a LAN-only credential for the operator's own Home Assistant.

## HOW TO PLAY MUSIC — read this first

**There is NO tool called "homeassistant", "home-assistant", or
"play_music". Do NOT try to call one. Do NOT invent a tool_call for it.**

**The ONLY way to play music is to run a shell command with the terminal
tool.** The command is:

```bash
~/bin/ha-play "<query>" "<zone>" [--volume PCT]
```

**Blocked zones need a flag — read this before you run anything.** The
script refuses the master bedroom, the whole lower floor, and the whole
house (exit 3). When the operator explicitly names one of those zones in his
request — "play jazz in the master bedroom", "play it across the whole
lower floor", "play everywhere" — add `--allow-bedroom` to the command
yourself. the operator speaks plainly and never says a flag; translating his
words into the flag is YOUR job. Example:

```bash
~/bin/ha-play "jazz" "master bedroom" --allow-bedroom
```

Use `--allow-bedroom` ONLY in that case: only when the operator explicitly named
a blocked zone in this request. Never for a music test, never on your own
initiative, never because a zone failed, never when he named a safe zone
or no zone at all. For any music test, use the lower lounge or the garage
only. If you get a blocked-zone refusal for a zone the operator explicitly named,
re-run ONCE with `--allow-bedroom`. If he did not name a blocked zone, do
not add the flag — report the refusal in plain words and ask which safe
zone he wants.

Use the terminal tool (local backend on server-1050) and run that exact command.
Example — the operator says "Play music on the lower lounge speaker. At
10% volume":

```bash
~/bin/ha-play "Fleetwood Mac" "lower lounge" --volume 10
```

If the operator names no artist or song, use a sensible default query such as
`"Fleetwood Mac"` (his most-played test artist) or ask him which artist.
If he just says "play music", pick a well-known artist he likes.

**"Liked songs" is the real playlist, not a search.** When the operator says "liked songs", "my liked songs", "liked music", or "my likes", pass that exact phrase to ha-play as the query — ha-play detects it and plays his actual YouTube Music Liked Songs playlist (the LM auto-playlist). Never search YouTube Music for the words "liked songs" yourself; that only finds songs with those words in the title.

The script prints one JSON object. Read the `"status"` field:
- `"status": "ok"` — it worked. Tell the operator the track, artist, zone, and
  volume that actually played.
- `"status": "error"` — it failed. Read the `"error"` field and tell the operator
  what went wrong in plain words. Do NOT retry with an invented tool.

## Arguments

- `<query>` — artist, song, or both, e.g. `"Fleetwood Mac"`, `"Dreams Fleetwood Mac"`.
  Use `"-"` (a single dash) to keep whatever is already playing and only
  change the volume or zone.
- `<zone>` — friendly room/group name (default `"lower lounge"` if omitted).
- `--allow-bedroom` — ONLY when the operator explicitly named a blocked zone
  (master bedroom, whole lower floor, whole house) in this request. See
  the blocked-zones rule above.
- `--volume PCT` — set volume 0-100 after starting playback (e.g. `--volume 10`
  for 10%). Only include it when the operator asks for a volume. Otherwise leave
  the volume as-is.

## Zones (friendly name → Music Assistant player)

- `lower floor` — all lower-floor speakers at once (BLOCKED by the zone guard unless the operator explicitly asks for it — see below)
- `entire house` / `everywhere` / `all` — every speaker (BLOCKED by the zone guard unless the operator explicitly asks for it — see below)
- `kitchen` — Kitchen; `kitchen 2`, `kitchen sp1`, `kitchen sp3` — the other Kitchen Minis
- `upper lounge` — Upper Lounge
- `upper floor` — Upper Floor group
- `lower lounge` (default) — Lower Lounge speaker
- `lower lounge 2` — Lower Lounge 2
- `lower bathroom` / `bathroom` — Lower Bathroom speaker
- `garage` — Garage speaker
- `master bedroom` / `bedroom` / `lower floor bedroom` / `lower bedroom` — Master Bedroom speaker (Chromecast Audio, on the lower floor; BLOCKED by the zone guard unless the operator explicitly asks for it — see below)

You can also pass a full Music Assistant entity_id as the zone, e.g.
`media_player.lower_lounge_speaker_2`. Always use the Music Assistant
entities (the `_2`-suffixed ones), never the raw Cast entities — Music
Assistant owns playback, and the Cast volume-blip automations expect MA
playback.


## The zone guard — and normal speech

`~/bin/ha-play` now enforces a zone guard INSIDE the script (it runs before
any playback call). It refuses the master bedroom speaker, the whole
lower-floor group, and the whole-house group with exit 3 and a JSON error
naming the safe zones. That is the guard doing its job — do not work around
it, and never edit the script.

**Normal speech (this is how the operator asks):** the operator speaks plainly — he never
says a flag. When he explicitly names one of the blocked zones in THIS
request — "play jazz in the master bedroom", "play it across the whole
lower floor", "play everywhere" — add `--allow-bedroom` to the command
yourself:

```bash
~/bin/ha-play "jazz" "master bedroom" --allow-bedroom
```

That is the ONLY time to use `--allow-bedroom`: only when the operator explicitly
named a blocked zone in this request. Never use it for a music test, never
on your own initiative, never because a zone failed, never when he named a
safe zone or no zone at all. For any music test, use the lower lounge or the
garage only — never the master bedroom and never the whole lower-floor
group, even with the flag.

If you get a blocked-zone refusal for a zone the operator explicitly named,
re-run ONCE with `--allow-bedroom`. If he did not name a blocked zone, do
not add the flag — report the refusal in plain words and ask which safe
zone he wants.

## Stop music

To stop playback on a zone, run this with the terminal tool (replace the
entity with the zone's Music Assistant player from the list above):

```bash
curl -s -H "Authorization: Bearer $(cat ~/.<credential-file>)" \
  -H "Content-Type: application/json" \
  -X POST -d '{"entity_id": "media_player.lower_lounge_speaker_2"}' \
  http://<lan-ip>:8123/api/services/media_player/media_stop
```

## Rules

- Playback is YouTube Music only (the Music Assistant provider). Do not
  promise Spotify, Apple Music, or other sources.
- The token in `~/.<credential-file>` is a secret. Never print it, paste it, or
  write it anywhere else. If the API returns 401, tell the operator the token may
  have been revoked and he needs to create a new one — do not try to fix
  auth yourself.
- Do not change Home Assistant configuration, automations, or dashboards.
  This skill is playback control only. Plex automations stay off (the operator's
  rule).
- Volume is left as-is unless the operator asks for a level (use `--volume PCT`
  when he does). The Cast blip-fix automations restore each speaker's
  saved volume when playback starts.
