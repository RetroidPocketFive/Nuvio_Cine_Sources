#!/usr/bin/env python3
"""Add typed Trakt and TVmaze API clients to the temporary OpenStream checkout.

This is migration groundwork. The current repository/screens remain TMDB-backed
until the catalogue, search, details and episode flows are migrated and tested.
"""
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "openstream"
gradle = root / "app/build.gradle.kts"
if not gradle.exists():
    raise SystemExit(f"OpenStream app Gradle file not found: {gradle}")

source = gradle.read_text(encoding="utf-8")
anchor = r'        buildConfigField("String", "TMDB_API_KEY", "\"$tmdbApiKey\"")'
if 'buildConfigField("String", "TRAKT_CLIENT_ID"' not in source:
    if anchor not in source:
        raise SystemExit("Could not find BuildConfig insertion point; upstream Gradle file changed.")
    source = source.replace(
        anchor,
        anchor + '''
        val traktClientId = listOfNotNull(
            localProperties.getProperty("TRAKT_CLIENT_ID"),
            providers.environmentVariable("TRAKT_CLIENT_ID").orNull
        ).firstOrNull { it.isNotBlank() }.orEmpty()
        buildConfigField("String", "TRAKT_CLIENT_ID", "\\\"$traktClientId\\\"")''',
        1
    )
    gradle.write_text(source, encoding="utf-8")

api_dir = root / "app/src/main/java/com/ivor/openstream/data/remote"
api_dir.mkdir(parents=True, exist_ok=True)
(api_dir / "TraktTvMazeApi.kt").write_text("""package com.ivor.openstream.data.remote

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import retrofit2.http.GET
import retrofit2.http.Path
import retrofit2.http.Query

/** Trakt v2 public catalogue responses. The Client ID is supplied by the app build. */
interface TraktApi {
    @GET("movies/trending")
    suspend fun trendingMovies(@Query("page") page: Int = 1, @Query("limit") limit: Int = 20, @Query("extended") extended: String = "full"): List<TraktTrendingMovie>

    @GET("movies/popular")
    suspend fun popularMovies(@Query("page") page: Int = 1, @Query("limit") limit: Int = 20, @Query("extended") extended: String = "full"): List<TraktMovie>

    @GET("movies/anticipated")
    suspend fun anticipatedMovies(@Query("page") page: Int = 1, @Query("limit") limit: Int = 20, @Query("extended") extended: String = "full"): List<TraktMovie>

    @GET("shows/trending")
    suspend fun trendingShows(@Query("page") page: Int = 1, @Query("limit") limit: Int = 20, @Query("extended") extended: String = "full"): List<TraktTrendingShow>

    @GET("shows/popular")
    suspend fun popularShows(@Query("page") page: Int = 1, @Query("limit") limit: Int = 20, @Query("extended") extended: String = "full"): List<TraktShow>

    @GET("shows/anticipated")
    suspend fun anticipatedShows(@Query("page") page: Int = 1, @Query("limit") limit: Int = 20, @Query("extended") extended: String = "full"): List<TraktShow>

    @GET("search/movie")
    suspend fun searchMovies(
        @Query("query") query: String,
        @Query("page") page: Int = 1,
        @Query("limit") limit: Int = 20,
        @Query("extended") extended: String = "full"
    ): List<TraktMovieSearchResult>

    @GET("search/show")
    suspend fun searchShows(
        @Query("query") query: String,
        @Query("page") page: Int = 1,
        @Query("limit") limit: Int = 20,
        @Query("extended") extended: String = "full"
    ): List<TraktShowSearchResult>

    @GET("movies/{id}")
    suspend fun movieDetails(@Path("id") id: String, @Query("extended") extended: String = "full"): TraktMovie

    @GET("shows/{id}")
    suspend fun showDetails(@Path("id") id: String, @Query("extended") extended: String = "full"): TraktShow
}

@Serializable
data class TraktIds(
    @SerialName("trakt") val trakt: Int? = null,
    @SerialName("slug") val slug: String? = null,
    @SerialName("imdb") val imdb: String? = null,
    @SerialName("tmdb") val tmdb: Int? = null,
    @SerialName("tvdb") val tvdb: Int? = null
)

@Serializable
data class TraktMovie(
    val title: String = "",
    val year: Int? = null,
    val ids: TraktIds = TraktIds(),
    val overview: String? = null,
    val released: String? = null,
    val runtime: Int? = null,
    val rating: Double? = null,
    val votes: Int? = null,
    val genres: List<String> = emptyList(),
    val certification: String? = null,
    val images: TraktImages? = null
)

@Serializable
data class TraktShow(
    val title: String = "",
    val year: Int? = null,
    val ids: TraktIds = TraktIds(),
    val overview: String? = null,
    val first_aired: String? = null,
    val runtime: Int? = null,
    val rating: Double? = null,
    val votes: Int? = null,
    val genres: List<String> = emptyList(),
    val certification: String? = null,
    val status: String? = null,
    val aired_episodes: Int? = null,
    val images: TraktImages? = null
)

@Serializable
data class TraktImages(
    val poster: List<String> = emptyList(),
    val fanart: List<String> = emptyList(),
    val thumb: List<String> = emptyList()
)

@Serializable
data class TraktTrendingMovie(val watchers: Int = 0, val movie: TraktMovie)
@Serializable
data class TraktTrendingShow(val watchers: Int = 0, val show: TraktShow)
@Serializable
data class TraktMovieSearchResult(val score: Double = 0.0, val movie: TraktMovie)
@Serializable
data class TraktShowSearchResult(val score: Double = 0.0, val show: TraktShow)

/** TVmaze is the episode/season authority for series metadata. */
interface TvMazeApi {
    @GET("search/shows")
    suspend fun searchShows(@Query("q") query: String): List<TvMazeSearchResult>

    @GET("shows/{id}")
    suspend fun showDetails(@Path("id") id: Int, @Query("embed") embed: String? = null): TvMazeShow

    @GET("shows/{id}/episodes")
    suspend fun episodes(@Path("id") id: Int, @Query("specials") specials: Int = 1): List<TvMazeEpisode>

    @GET("shows/{id}/seasons")
    suspend fun seasons(@Path("id") id: Int): List<TvMazeSeason>
}

/** Map Trakt image URLs to the app's image path fields. Coil's image loader caches requests locally. */
fun TraktMovie.toAnimeDto(): AnimeDto = AnimeDto(
    id = ids.tmdb ?: 0,
    movieTitle = title,
    overview = overview,
    posterPath = images?.poster?.firstOrNull()?.let { if (it.startsWith("http")) it else "https://$it" },
    backdropPath = images?.fanart?.firstOrNull()?.let { if (it.startsWith("http")) it else "https://$it" },
    releaseDate = released ?: year?.let { "$it-01-01" },
    voteAverage = rating,
    mediaType = "movie",
    popularity = votes?.toDouble()
)

fun TraktShow.toAnimeDto(): AnimeDto = AnimeDto(
    id = ids.tmdb ?: 0,
    tvName = title,
    overview = overview,
    posterPath = images?.poster?.firstOrNull()?.let { if (it.startsWith("http")) it else "https://$it" },
    backdropPath = images?.fanart?.firstOrNull()?.let { if (it.startsWith("http")) it else "https://$it" },
    firstAirDate = first_aired?.take(10) ?: year?.let { "$it-01-01" },
    voteAverage = rating,
    genreIds = if (genres.any { it.equals("anime", true) }) listOf(16) else emptyList(),
    mediaType = "tv",
    popularity = votes?.toDouble()
)

@Serializable
data class TvMazeSearchResult(val score: Double = 0.0, val show: TvMazeShow)

@Serializable
data class TvMazeShow(
    val id: Int,
    val name: String = "",
    val summary: String? = null,
    val premiered: String? = null,
    val ended: String? = null,
    val status: String? = null,
    val runtime: Int? = null,
    val averageRuntime: Int? = null,
    val genres: List<String> = emptyList(),
    val rating: TvMazeRating? = null,
    val image: TvMazeImage? = null,
    val externals: TvMazeExternalIds? = null,
    val network: TvMazeNetwork? = null,
    val webChannel: TvMazeNetwork? = null
)

@Serializable
data class TvMazeRating(val average: Double? = null)

@Serializable
data class TvMazeImage(val medium: String? = null, val original: String? = null)

@Serializable
data class TvMazeExternalIds(
    @SerialName("tvrage") val tvrage: Int? = null,
    @SerialName("thetvdb") val tvdb: Int? = null,
    val imdb: String? = null
)

@Serializable
data class TvMazeNetwork(val id: Int? = null, val name: String? = null, val country: TvMazeCountry? = null)

@Serializable
data class TvMazeCountry(val name: String? = null, val code: String? = null, val timezone: String? = null)

@Serializable
data class TvMazeSeason(
    val id: Int,
    val url: String? = null,
    val number: Int? = null,
    val name: String? = null,
    val episodeOrder: Int? = null,
    val premiereDate: String? = null,
    val endDate: String? = null,
    val image: TvMazeImage? = null,
    val summary: String? = null
)

@Serializable
data class TvMazeEpisode(
    val id: Int,
    val name: String = "",
    val season: Int = 0,
    val number: Int? = null,
    val airdate: String? = null,
    val airtime: String? = null,
    val runtime: Int? = null,
    val summary: String? = null,
    val image: TvMazeImage? = null,
    val rating: TvMazeRating? = null
)
""", encoding="utf-8")

module_dir = root / "app/src/main/java/com/ivor/openstream/di"
(module_dir / "MetadataProviderModule.kt").write_text("""package com.ivor.openstream.di

import com.ivor.openstream.BuildConfig
import com.ivor.openstream.data.remote.TraktApi
import com.ivor.openstream.data.remote.TvMazeApi
import com.ivor.openstream.data.settings.AppDns
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import kotlinx.serialization.json.Json
import okhttp3.OkHttpClient
import okhttp3.MediaType.Companion.toMediaType
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object MetadataProviderModule {
    @Provides
    @Singleton
    fun provideTraktApi(json: Json, dns: AppDns): TraktApi {
        val contentType = "application/json".toMediaType()
        val client = OkHttpClient.Builder()
            .dns(dns)
            .addInterceptor { chain ->
                val request = chain.request().newBuilder()
                    .header("trakt-api-version", "2")
                    .header("trakt-api-key", BuildConfig.TRAKT_CLIENT_ID)
                    .header("Content-Type", "application/json")
                    .build()
                chain.proceed(request)
            }
            .build()
        return Retrofit.Builder()
            .baseUrl("https://api.trakt.tv/")
            .client(client)
            .addConverterFactory(json.asConverterFactory(contentType))
            .build()
            .create(TraktApi::class.java)
    }

    @Provides
    @Singleton
    fun provideTvMazeApi(json: Json, dns: AppDns): TvMazeApi {
        val contentType = "application/json".toMediaType()
        val client = OkHttpClient.Builder().dns(dns).build()
        return Retrofit.Builder()
            .baseUrl("https://api.tvmaze.com/")
            .client(client)
            .addConverterFactory(json.asConverterFactory(contentType))
            .build()
            .create(TvMazeApi::class.java)
    }
}
""", encoding="utf-8")
print("Installed typed Trakt/TVmaze API clients and BuildConfig wiring.")
