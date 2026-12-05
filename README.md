# RetroidPocketFive Cine Sources v11.0.0 — VidRift

This is a VidRift-only Nuvio provider. CineJoy, CineWave and CineSrc are not included.

## Playback model

The provider returns VidRift's documented iframe URL as an `Embed` stream. It deliberately does not fetch the embed page or attempt to extract media URLs: VidRift documents that its `/embed/*` routes must be loaded inside an iframe and return 403 to scripted fetches.

## URL patterns

- Movie: `https://embed.vidrift.net/embed/movie/{tmdb_id}`
- TV: `https://embed.vidrift.net/embed/tv/{tmdb_id}/{season}/{episode}`

Example Fight Club (TMDB 550):

`https://embed.vidrift.net/embed/movie/550`

## Important compatibility test

This provider depends on Nuvio's player correctly rendering streams marked `quality: "Embed"` as an unsandboxed iframe with fullscreen and autoplay permissions. The provider can generate the correct URL, but successful in-app playback must be confirmed on the target Nuvio Android build.

Do not add an iframe `sandbox` attribute. VidRift's documentation says sandboxing prevents playback. Keep the iframe's normal referrer policy.

## Build

Run `node build.js` to copy `src/vidrift/index.js` to `providers/vidrift.js`.
