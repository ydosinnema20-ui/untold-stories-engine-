# UNTOLD STORIES

A faceless storytelling studio. The public website is a static dashboard; this repository also contains a small Node.js API starter for secure AI story generation.

## Current status
- Static studio dashboard: live on Render.
- Story records in the dashboard: currently saved in the browser's local storage; export backups regularly.
- API starter: health/status endpoints and an AI story-generation endpoint.
- AI generation is intentionally inactive until the owner configures a provider.
- YouTube upload and analytics are not connected yet.

## API
- `GET /health` — health check.
- `GET /api/status` — reports whether integrations are configured; never returns secret values.
- `POST /api/story/generate` — generates an original story using an OpenAI-compatible chat-completions endpoint.

Example request:
```json
{
  "title": "The Last Message",
  "genre": "Mystery",
  "format": "YouTube Short (under 60 sec)",
  "premise": "A woman receives a text from a phone number that was disconnected years ago.",
  "tone": "Suspenseful"
}
```

## Private Render environment variables
Set these only in the Render dashboard, never in Git:
- `AI_API_KEY`
- `AI_BASE_URL` (base URL for an OpenAI-compatible API)
- `AI_MODEL`

YouTube integration, when implemented, will use OAuth credentials stored as private environment variables. Do not commit credentials or tokens.

## Deploying the API on Render
Create a Node web service from this repository:
- Runtime: Node
- Build command: `npm install` (no external packages are currently required)
- Start command: `npm start`
- Health check path: `/health`
- Region: Frankfurt
- Plan: Free

## Roadmap
1. Connect the studio UI to the API and add script review/editing.
2. Add secure, persistent story storage (database) and a production job queue.
3. Add voice-over and video-rendering adapters.
4. Add YouTube OAuth, upload scheduling and analytics.
5. Add performance feedback loops based on retention, viewed-vs-swiped and watch time.

A target such as 30 million views/month is an ambition, not a guaranteed outcome. The system should optimize from measured channel data rather than promise results.
