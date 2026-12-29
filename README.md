# YouTube Automation Starter

This is a **starter scaffold**, not a finished studio-quality video generator. It demonstrates the cloud workflow structure for two channels. The first version creates a simple motion-card video with narration; it does not create advanced character animation.

## Before publishing this repository
- Review the code and workflow.
- A public repository exposes its source code. Never put passwords, API keys, OAuth tokens, or channel credentials in files.
- Store credentials only in GitHub Actions Secrets.
- Keep `ENABLE_UPLOADS` disabled until private test uploads have succeeded.

## What it currently does
- Runs on a daily GitHub Actions schedule (09:00 India time is 03:30 UTC).
- Creates one simple sample video per channel.
- Uploading is deliberately disabled unless `ENABLE_UPLOADS` is set to `true` and the required secrets are configured.
- Uses free GitHub-hosted standard runners for public repositories, subject to GitHub's current terms and limits.

## Important limitations
- GitHub-hosted standard runners are CPU machines, not free generative-video GPUs.
- This scaffold does not yet create genuinely researched 10–15 minute stories or polished 2D animation.
- Two finished 10–15 minute videos every day cannot be guaranteed with free resources. Measure render time and quality before enabling daily publishing.
- The scheduled workflow starts at approximately 09:00 IST, but GitHub may delay scheduled jobs. Do not rely on an exact minute.

## Local test
Python 3.11+ and FFmpeg are required.

```bash
pip install -r requirements.txt
python automation/run_pipeline.py --channel cartoon --output output/cartoon.mp4
python automation/run_pipeline.py --channel mystery --output output/mystery.mp4
```

## GitHub setup
1. Create a **public** repository if you choose the free public-runner route.
2. Add these repository Actions variables/secrets only after reviewing the workflow:
   - Variable `ENABLE_UPLOADS` = `false` initially.
   - Optional Telegram secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
3. YouTube upload credentials are not configured in this starter. Set them up separately only after we have reviewed the upload flow and tested a private video.
4. In GitHub, open **Actions** and enable workflows.

## Phone control
Install GitHub Mobile to monitor workflow runs and receive supported notifications. YouTube Studio can monitor channel uploads. Telegram notifications can be added after the bot is created and its token is saved as a GitHub Secret.


## BrambleBop production branch (in progress)

Development is happening on the separate branch `bramblebop-production-v1`. The default `main` branch and existing upload workflow have not been changed.

### Story draft test
The first production milestone adds a structured original-story generator and a technical media QC gate.

1. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
2. Add `GEMINI_API_KEY` using an API key created in Google AI Studio. Never put the key in a source file or paste it into chat.
3. Open **Actions → BrambleBop Story Draft → Run workflow**.
4. Optionally enter a theme, then run it.
5. Download the `bramblebop-story-draft` artifact and review the JSON screenplay.

The story workflow only creates a screenplay draft. It does not render or upload a video. The technical QC script is not an artistic review and must not be treated as approval for public publishing.
