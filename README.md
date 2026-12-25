# UNTOLD STORIES

A faceless English-language storytelling channel with a scheduled, no-monthly-fee video workflow.

## Daily publishing workflow
- GitHub Actions starts the workflow daily at 13:00 UTC (14:00 in Dutch winter time, 15:00 in summer time).
- The workflow creates an original mystery/suspense story, English narration, sentence-timed captions, procedurally generated 3D block-character scenes rendered headlessly with Blender, and a 1080×1920 MP4.
- Piper neural text-to-speech generates the English voice-over.
- The finished MP4 is uploaded automatically to the connected UNTOLD STORIES YouTube channel with public visibility.
- GitHub Actions retains the source/output artifact for 7 days.
- Scheduled GitHub Actions runs can be delayed during busy periods or disabled by GitHub after prolonged repository inactivity. A successful workflow run is required for a successful upload.

## Story quality
- The free local story generator uses several distinct story blueprints rather than one repeated plot structure.
- Each story has a direct opening hook, a concrete clue, escalation, a reveal and a final payoff.
- A word-count check prevents stories that are too short or too long from proceeding.
- The workflow does not use a paid generative AI API. A future optional AI provider can be configured through private Render environment variables, but is not required for daily production.

## Run video production manually
1. Open [Daily story video workflow](https://github.com/ydosinnema20-ui/untold-stories-engine-/actions/workflows/daily-story-video.yml).
2. Select **Run workflow**.
3. Optionally enter a title, premise and genre.
4. Open the completed run to inspect its status and download the `untold-stories-<run number>` artifact.

## API
- `GET /health` — API health check.
- `GET /api/status` — reports configured integrations without exposing secrets.
- `POST /api/story/generate` — returns a free template-generated story, or uses the optional AI provider when configured.
- `POST /api/youtube/upload` — uploads a completed MP4 to YouTube as public; requires the private upload secret and OAuth credentials.

## Private Render environment variables
Optional AI integration:
- `AI_API_KEY`
- `AI_BASE_URL`
- `AI_MODEL`

YouTube upload:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`
- `YOUTUBE_UPLOAD_SECRET` (the matching secret is stored in GitHub Actions)

Never put secrets in Git or share them in chat.

## Limitations
- Views, subscribers and revenue are not guaranteed. YouTube distribution depends on viewer response and platform recommendations.
- Public view counts do not provide private retention, swipe-away or impression data. Those require channel-owner analytics access.
- The story generator is a free rule-based system, not a generative AI writer. Its blueprints are varied but still need ongoing editorial improvement.
- Visual scenes are illustrated and animated with camera movement; they are not generated cinematic footage.
- The channel's private YouTube Analytics are not yet connected to the vidIQ audit integration.

## Optimization priorities
1. Improve story originality, hooks, clarity and narrative payoff.
2. Make each illustrated scene match the story's setting and key objects.
3. Measure Shorts stayed-to-watch, average view duration and retention once owner analytics are connected.
4. Test story topics, titles and opening lines using actual viewer response.
