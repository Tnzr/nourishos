# 2:30 UX Walkthrough Pitch Deck Demo Specification

## Deadline and purpose

Target completion: **3:45 PM local time**, before the 4:00 PM hackathon submission deadline. The video is a narrated UX walkthrough pitch deck: it should sell the problem, show the product workflow, and make the social impact obvious even if the live app is imperfect.

## Duration and format

- Target runtime: **2 minutes 30 seconds**.
- Maximum runtime: **2 minutes 45 seconds**.
- Format: MP4, 1080p preferred.
- Audio: clear generated or recorded narration.
- Captions/script must be stored in `demo-video/script.md`.

## Required narrative arc

1. **0:00-0:12 — Hook:** food data exists, but communities cannot turn it into coordinated action.
2. **0:12-0:28 — Problem:** fragmented federal/public datasets leave officials and nonprofits planning from disconnected spreadsheets.
3. **0:28-0:42 — Product promise:** NourishOS converts public evidence into food sovereignty intelligence and development plans.
4. **0:42-1:20 — UX walkthrough:** map, layer toggles, geography selection, original indicators beside derived scores.
5. **1:20-1:48 — AI planning:** stakeholder selection, generated city/community action plan, data-vintage and guardrail callouts.
6. **1:48-2:08 — Impact/ROI:** quality of life, economic development, resilience, better grant targeting.
7. **2:08-2:30 — Architecture/close:** Snowflake + Gemma evidence pipeline, roadmap, memorable closing line.

## Visual production path

Preferred efficient path:

1. Create final slide deck or storyboard frames.
2. Record screen walkthrough of the working prototype once the required milestone is reached.
3. Interleave product captures with pitch/context slides.
4. Add ElevenLabs narration.
5. Export MP4 and upload/link in Devpost/README.

Fallback if the running prototype is incomplete:

1. Use polished slide mockups and real screenshots of partial implementation.
2. Narrate the intended workflow honestly as a prototype walkthrough.
3. Never claim implemented capabilities that do not exist.

## ElevenLabs usage

- API key exists as `secret:personal:ELEVENLABS_API_KEY`.
- Use a clear professional voice suitable for a policy/venture pitch.
- Generate narration in sections so one bad segment can be regenerated without redoing the full video.
- Keep voice speed moderate; approximately 145-165 words per minute.
- Store generated audio in `demo-video/audio/` and final narration script in `demo-video/script.md`.

## Narration requirements

- Do not invent traction, partnerships or validated outcomes.
- Say “prototype methodology” when referencing composite scores.
- Explicitly mention Snowflake and Gemma.
- Emphasize original data plus derived signal transparency.
- Mention multilingual/community-facing output only if implemented or clearly framed as roadmap.

## Completion checklist

- [ ] Final script written and reviewed.
- [ ] Slide/storyboard frames final.
- [ ] Prototype milestone reached or fallback capture plan triggered.
- [ ] ElevenLabs narration generated or manual narration recorded.
- [ ] Audio synchronized with visuals.
- [ ] Runtime verified under 2:45.
- [ ] Video exported as MP4.
- [ ] Link tested in incognito.
- [ ] Link added to README and Devpost copy.
