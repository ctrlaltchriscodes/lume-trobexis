# Webflow build notes: Trobexis Nouveau

Site `6b2db2c7d719e4772efd18b5`, staging https://trobexis-nouveau.webflow.io. The live gettrobexis.com site is never touched.

## State (25 Dec 2026)
- Home is built and published to staging: all ten sections, photos (AVIF), world map (WebP), fonts, favicon.
- Not built yet: the other twelve pages, global components (navbar, CTA, footer are plain elements on Home), CMS collections, interactions, hover states, mobile menu, page titles and meta, 404.
- Colours are raw `var(--_color---…)` references. They resolve on the published site but are not bound to variables in the Designer.

## whtml builder traps found on Home
1. **Inline `<span>` children can be dropped.** Some spans came out as literal `##INLINE0##` text. After every insert, query elements for text `##INLINE` and rebuild any hit (remove the String node, insert the span on its own).
2. **A combo whose base span was dropped becomes a global class.** `.filter.is-active` and `.button_icon.is-v2` published as bare `.is-active` / `.is-v2` and restyled unrelated elements. Fix: detach, `remove_style`, `create_style` with `parent_style_names`, reattach. A parentless combo the API cannot address is cleared with Designer > Style selectors > Clean up unused styles.
3. **`update_style` with no parent picks the first style of that name**, not the parentless one. Always pass `parent_style_names` for combos.
4. Resending CSS for an existing class makes a `name-1` duplicate. `out/sent.json` lists what has been sent.
5. `css` cannot be a file reference; `html` can (`sha256:<hex>:<path>`, 2,000+ characters).

## Checks after each publish (run in a signed-in browser on staging)
- No stylesheet rule whose selector is a bare `.is-*` combo name (`.is-v2`, `.is-active`).
- No `##INLINE` in body text; every image has a natural width.
- Section heights against the prototype at 1440 and 390 (Home matched within a 15px scrollbar difference).

## Assets
Photos imported with `import_image_from_url` from this repo's raw GitHub URLs, then `compress_assets` to AVIF (12.1 MB to 264 KB for six). The map is `assets/embeds/world-map-v2.webp`, rendered from `world-map.svg` with Geist Mono embedded.
