# Bundled assets

Assets are included locally so airplane mode does not remove fonts or globe
rendering. No CDN requests are needed at runtime.

| Asset | Version/source | License included |
| --- | --- | --- |
| Three.js | r128, matching the website; CDN bytes verified against the website's SHA-384 integrity value | `app/src/main/assets/vendor/THREE-LICENSE.txt` (MIT) |
| Barlow, Barlow Condensed, Spectral, B612 Mono | The website's self-hosted faces in `static/fonts`, copied at build time with `static/css/tokens.css` | `static/fonts/OFL-*.txt`, packaged as `assets/static/fonts/OFL-*.txt` (OFL) |
| Museum globe and boundary GeoJSON | Existing repository `static/js` and `static/data` assets | See their source and repository attribution |

AndroidX and Kotlin dependencies are resolved by Gradle from Google/Maven Central
with versions pinned in the build files. Build outputs and downloaded dependency
caches are not committed. The Gradle wrapper and Room schema are checked in.
