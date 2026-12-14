# Retroid Android app (OpenStream + VidRift)

This folder contains the Retroid-specific build recipe. The Android app source is fetched from the upstream OpenStream `beta` branch at build time; the upstream repository is not copied into or modified by this project.

The build applies a small local patch that detects VidRift embed URLs and opens them in a visible Android WebView instead of sending them to Media3/ExoPlayer. VidRift is an iframe/embed player, not a direct MP4/HLS stream.

## Build an APK

1. Open the **Actions** tab in this repository.
2. Select **Build Retroid APK**.
3. Press **Run workflow**.
4. When it finishes, open the run and download the `retroid-apk` artifact.
5. Install the APK on the Retroid.

The workflow builds the upstream OpenStream project with the VidRift patch. It does not change the existing Nuvio provider files in the repository.

## Metadata migration: Trakt + TVmaze

The APK workflow now adds typed Trakt v2 and TVmaze API clients to the OpenStream checkout and exposes the Trakt Client ID through `BuildConfig.TRAKT_CLIENT_ID`. This is the first migration stage only: the existing OpenStream repository/screens still use TMDB until the catalogue, search, details, and episode flows are migrated and tested. Do not remove the TMDB secret yet or assume the new providers are already powering the home screen.

Create a Trakt application at https://trakt.tv/oauth/applications and add its **Client ID** as a repository Actions secret named `TRAKT_CLIENT_ID`. Do not add the Client Secret; public catalogue requests use the Client ID. TVmaze's public API does not require a key.

## Notes

- Requires Android 8.0 (API 26) or newer, matching the upstream app's minimum SDK.
- **A personal TMDB API key is required for the catalogue to load reliably.** The upstream app falls back to TMDB's heavily rate-limited `DEMO_KEY` when no key is supplied. Before building, add a repository Actions secret named `TMDB_API_KEY`: open Settings → Secrets and variables → Actions → New repository secret. Create a free API key at https://www.themoviedb.org/settings/api. The workflow now stops with a clear error if this secret is missing, instead of uploading an APK likely to show an empty catalogue.
- This is an unsigned debug APK for personal installation/testing.
- OpenStream is licensed under MIT. Its original license and attribution remain with the upstream source fetched during the build.
- The WebView uses the official VidRift embed URL supplied by the provider. It does not extract direct media URLs or bypass site protections.
