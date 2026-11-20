# publisher

Uploads finished clips from ../clipper/out/ to YouTube Shorts through the
YouTube Data API v3. It only ever reads that folder.

## Commands

    python -m publisher status
    python -m publisher once
    python -m publisher run

dry_run: true applies every rule and prints what it would upload without
building an adapter or touching credentials.

## Quota

videos.insert has its own bucket, separate from the 10,000-unit pool: 100 calls
per day, 1 unit each, resetting at midnight Pacific. Verified against
https://developers.google.com/youtube/v3/determine_quota_cost (2026-11-12 UTC).

## Credentials

Google Cloud console, enable YouTube Data API v3, OAuth consent screen External,
own account as test user, OAuth client ID Desktop app, values into .env, then
first non-dry run opens a browser and writes .secrets/token.json.

## Verified

20 tests pass with a fake adapter and fake clock. No re-upload after restart.
Interrupted uploads are not retried while retry_failed is false. Cap, clamp, gap
and score all block. Dry run never builds an adapter.

## Not verified

Real upload, resumable chunk recovery.
