# Webflow build notes: Trobexis Nouveau

Site `6b2db2c7d719e4772efd18b5`, staging https://trobexis-nouveau.webflow.io. The live gettrobexis.com site is never touched.

## State (25 Dec 2026)
- All fifteen pages are built and published to staging (IDs in `ids.json`): Home, Platform, Industries, four industry pages (folder `industry`), Partners, About, Our experts, Insights, one article (folder `insight`), Contact, Book a demo, Privacy policy.
- Navbar, CTA and Footer are components (group Global), used on every page.
- Every page has a title and meta description.
- Hovers are CSS transitions on the classes (links underline to amber, rows fill amber). Four interactions exist: `i-aa30e017` Step through handover stages on scroll (site, class `steps`), `i-84a4b32e` Scale button icon on hover (site, class `button`, target `button_icon` filtered `within` the trigger so only the hovered button moves), `i-4c5de336` / `i-40b9e225` Open / Close mobile menu on click (Navbar component; menu layer `67842f8a-…85218`).
- Not built yet: CMS collections (industry pages and the article are static pages for now), 404, Open Graph image, form label `for` links and success/error copy, page links (links are plain URLs). Figma has not been synced with the menu, hovers, stages motion or spec-row spacing.
- Build with `python3 ../webflow/site.py` from `builder/`; it writes `out/pages/<page>.html` and `.css` and the shared `out/registry.json`.
- Colours are raw `var(--_color---…)` references. They resolve on the published site but are not bound to variables in the Designer.

## whtml builder traps found on Home
1. **Inline `<span>` children can be dropped.** Some spans came out as literal `##INLINE0##` text. After every insert, query elements for text `##INLINE` and rebuild any hit (remove the String node, insert the span on its own).
2. **A combo whose base span was dropped becomes a global class.** `.filter.is-active` and `.button_icon.is-v2` published as bare `.is-active` / `.is-v2` and restyled unrelated elements. Fix: detach, `remove_style`, `create_style` with `parent_style_names`, reattach. A parentless combo the API cannot address is cleared with Designer > Style selectors > Clean up unused styles.
3. **`update_style` with no parent picks the first style of that name**, not the parentless one. Always pass `parent_style_names` for combos.
4. Resending CSS for an existing class makes a `name-1` duplicate. `out/sent.json` lists what has been sent.
5. `css` cannot be a file reference; `html` can (`sha256:<hex>:<path>`, 2,000+ characters).

6. **A base class first used only as a combo parent is created empty.** Sending its CSS later lands on a `name-1` copy (`section_story-1` did this). Fix: copy the properties onto the original, move the element back, delete the copy. `site.py` now only helps when the base's styles are already known from an earlier page.
7. **Whole pages go in as one action** (`page-wrapper` root, HTML by file reference). `span` is converted to `div` first (`display:inline` where it was inline), which stopped the dropped-label bug on all fourteen pages.
8. **Image `src` set to the asset's S3 `hostedUrl`** links the managed asset on insert, so no `set_image_asset` pass is needed.
9. **Forms:** the class on `<form>` lands on Webflow's Form Block wrapper. The inner form gets `form_inner` (`display: contents`), the submit becomes an input (`button is-submit`, label via the `buttonText` setting, no icon), and renaming a field can change its id's case.

## Checks after each publish (run in a signed-in browser on staging)
- No stylesheet rule whose selector is a bare `.is-*` combo name (`.is-v2`, `.is-active`).
- No `##INLINE` in body text; every image has a natural width.
- Section heights against the prototype at 1440 and 390 (Home matched within a 15px scrollbar difference).

## Assets
Photos imported with `import_image_from_url` from this repo's raw GitHub URLs, then `compress_assets` to AVIF (12.1 MB to 264 KB for six). The map is `assets/embeds/world-map-v2.webp`, rendered from `world-map.svg` with Geist Mono embedded.

## Interactions (IX3 via data_interactions_tool)
- A Set action (`tt:3`) that only shows an element will not replay after another interaction hides it; pair it with a tween and make the close timeline tween then hide (`position` on the hide). The first close-only-Set version left the menu open on the second close.
- Child-of-trigger hover: target the child class with `filterContext {relationship:"within", filterBy:["wf:class",[<trigger class id>]]}`. Verified: only the hovered button's icon scales.
- Stagger on a class target runs in DOM order per `steps` block; verified on staging at 0.45s each.
