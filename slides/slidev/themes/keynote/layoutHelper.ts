/** Prefix root-absolute asset paths (`/photo.jpg` from public/) with the build's base URL, so
 *  images still load when the deck is built with `--base ./` (for example as a Claude artifact). */
export function resolveAssetUrl(url: string) {
  return url.startsWith('/') ? import.meta.env.BASE_URL + url.slice(1) : url
}
