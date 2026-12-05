/* RetroidPocketFive Nuvio provider: VidRift iframe integration.
 * VidRift requires its /embed/* URL to be framed, not fetched as HTML.
 */
var PROVIDER = "vidrift";
var EMBED_BASE = "https://embed.vidrift.net";

function makeEmbedUrl(tmdbId, mediaType, season, episode) {
  var id = encodeURIComponent(String(tmdbId));
  if (mediaType === "movie") {
    return EMBED_BASE + "/embed/movie/" + id;
  }
  var s = Number(season);
  var e = Number(episode);
  if (!isFinite(s) || !isFinite(e) || s < 1 || e < 1 || Math.floor(s) !== s || Math.floor(e) !== e) {
    return null;
  }
  return EMBED_BASE + "/embed/tv/" + id + "/" + s + "/" + e;
}

function getStreams(tmdbId, mediaType, season, episode) {
  if (!tmdbId) return Promise.resolve([]);
  if (mediaType !== "movie" && mediaType !== "tv") return Promise.resolve([]);

  var url = makeEmbedUrl(tmdbId, mediaType, season, episode);
  if (!url) return Promise.resolve([]);

  var title = mediaType === "movie"
    ? "VidRift Movie Player"
    : "VidRift TV Player S" + Number(season) + "E" + Number(episode);

  // Nuvio's Embed quality marks this as a player/embed URL. Do not fetch it:
  // VidRift documents that /embed/* must be loaded in an iframe.
  return Promise.resolve([{
    name: "VidRift",
    title: title,
    url: url,
    quality: "Embed"
  }]);
}

exports.getStreams = getStreams;
