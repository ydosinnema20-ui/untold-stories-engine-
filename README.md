# UNTOLD STORIES

A faceless storytelling studio with a free, scheduled video-production workflow.

## Current components
- Static studio dashboard on Render.
- Browser-local story library with JSON export (not yet shared across devices).
- Node API with health/status endpoints and story generation.
- No-cost template-based story generation when no external AI provider is configured. This is structured template writing, not a generative AI model.
- Optional OpenAI-compatible AI integration, disabled until private credentials are configured.
- GitHub Actions workflow that creates a vertical MP4 every day at 13:00 UTC and on manual request.
- Video workflow uses FFmpeg, four illustrated scenes with slow camera movement, and Piper neural English narration; artifacts are retained for 7 days.
- YouTube upload and analytics are not connected. Videos must currently be downloaded from Actions and uploaded manually.

## Run video production now
1. Open [Daily story video workflow](https://github.com/ydosinnema20-ui/untold-stories-engine-/actions/workflows/daily-story-video.yml).
2. Select **Run workflow**.
3. Optionally enter a title, premise and genre.
4. Open the completed run and download the `untold-stories-<run number>` artifact.

The workflow also runs daily at 13:00 UTC. GitHub scheduled workflows can be delayed during busy periods and may be disabled by GitHub if a repository has prolonged inactivity.

## API
- `GET /health` — health check.
- `GET /api/status` — reports configured integrations without exposing secrets.
- `POST /api/story/generate` — returns a template-generated story at no API cost, or uses the optional AI provider when configured.

Example request:
```json
{
  "title": "The Last Message",
  "genre": "Mystery",
  "format": "YouTube Short (under 60 sec)",
  "premise": "A woman receives a text from a number disconnected years ago.",
  "tone": "Suspenseful"
}
```

## Optional private Render environment variables
Set only in Render's private environment settings, never in Git:
- `AI_API_KEY`
- `AI_BASE_URL`
- `AI_MODEL`

These are optional; the free template engine works without them.

## Known limitations
- The template story engine produces repeatable story structures; it is not equivalent to a creative LLM.
- eSpeak NG voice is synthetic and may sound robotic.
- Video visuals are currently typography-led, not AI-generated cinematic footage.
- GitHub Actions stores MP4 artifacts for 7 days; no permanent media library is configured.
- No YouTube OAuth, automatic publishing, channel analytics, or retention-based optimization is configured.
- Browser-local stories are not synchronized to the API or database.

## Next implementation stages
1. Add a persistent database and connect studio records to it.
2. Continue improving illustrated scenes, motion, captions and sound design using free tools.
3. Add optional YouTube OAuth, upload and scheduling after the channel owner authorizes it.
4. Add analytics and measured content optimization.

A target such as 30 million views/month is an ambition, not a guaranteed outcome. No system can guarantee views.
