#!/usr/bin/env python3
"""Apply the Retroid VidRift WebView integration to an OpenStream checkout."""
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "openstream"
player = root / "app/src/main/java/com/ivor/openstream/presentation/player/PlayerScreen.kt"
if not player.exists():
    raise SystemExit(f"OpenStream PlayerScreen.kt not found: {player}")

source = player.read_text(encoding="utf-8")
import_line = "import com.ivor.openstream.presentation.player.components.ExoPlayerView"
new_import = "import com.ivor.openstream.presentation.player.components.VidRiftWebView"
if new_import not in source:
    if import_line not in source:
        raise SystemExit("Could not find ExoPlayerView import insertion point; upstream file changed.")
    source = source.replace(import_line, import_line + "\n" + new_import, 1)

needle = "} else if (hasUrl && currentUrl != null) {"
replacement = """} else if (
                    hasUrl && currentUrl != null &&
                    activeServer?.url?.contains("embed.vidrift.net", ignoreCase = true) == true
                ) {
                    key(currentUrl) {
                        VidRiftWebView(
                            url = currentUrl,
                            onBackClick = {
                                if (isFullscreen) exitFullscreen() else onBackClick()
                            },
                            modifier = Modifier.fillMaxSize()
                        )
                    }
                } else if (hasUrl && currentUrl != null) {"""
if "VidRiftWebView(" not in source:
    if source.count(needle) != 1:
        raise SystemExit(f"Expected one player branch insertion point, found {source.count(needle)}; upstream file changed.")
    source = source.replace(needle, replacement, 1)
player.write_text(source, encoding="utf-8")

component = root / "app/src/main/java/com/ivor/openstream/presentation/player/components/VidRiftWebView.kt"
component.parent.mkdir(parents=True, exist_ok=True)
component.write_text("""package com.ivor.openstream.presentation.player.components

import android.annotation.SuppressLint
import android.view.ViewGroup
import android.webkit.CookieManager
import android.webkit.WebChromeClient
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.compose.BackHandler
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.viewinterop.AndroidView

/**
 * Visible WebView player for official VidRift embed pages.
 * Embed pages are intentionally rendered as web content; they are not direct media URLs.
 */
@SuppressLint("SetJavaScriptEnabled")
@Composable
fun VidRiftWebView(
    url: String,
    onBackClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    val context = LocalContext.current
    val webView = remember(context) {
        WebView(context).apply {
            layoutParams = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.databaseEnabled = true
            settings.mediaPlaybackRequiresUserGesture = false
            settings.loadsImagesAutomatically = true
            settings.mixedContentMode = WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE
            CookieManager.getInstance().setAcceptCookie(true)
            CookieManager.getInstance().setAcceptThirdPartyCookies(this, true)
            webViewClient = WebViewClient()
            webChromeClient = WebChromeClient()
            isFocusable = true
            isFocusableInTouchMode = true
        }
    }

    BackHandler {
        if (webView.canGoBack()) webView.goBack() else onBackClick()
    }

    androidx.compose.runtime.LaunchedEffect(url) {
        if (webView.url != url) webView.loadUrl(url)
    }

    AndroidView(
        factory = { webView },
        modifier = modifier,
        update = { view ->
            if (view.url != url) view.loadUrl(url)
        }
    )

    DisposableEffect(webView) {
        onDispose {
            (webView.parent as? ViewGroup)?.removeView(webView)
            webView.stopLoading()
            webView.destroy()
        }
    }
}
""", encoding="utf-8")
print("VidRift patch applied.")
