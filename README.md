# Trobexis on Linehaul

A pitch prototype: gettrobexis.com rebuilt on the Linehaul system, with an evolved Trobexis brand. Forked from `lume-linehaul` on 25 December 2026. Linehaul itself is untouched.

**Open `trobexis-prototype.html` in a browser.** It's one file with every page, working links, forms and motion. The brand sheet is at `#/brand` (also linked in the footer).

Nothing here has been shown to Trobexis, and nothing on the live site has changed.

## What changed from Linehaul

| | Linehaul | Trobexis |
|---|---|---|
| Thread | One consignment number, dock to door | One mobilisation, `MOB 4471-0926`, door to deck and home again |
| Ink | `#0F1416` | Deck navy `#001632` (their footer navy) |
| Accent | Hi-vis lime | Beacon amber `#FFB607` (their button amber), deep `#E89C00` |
| Brand blue | none | `#004E89`, kept for the mark |
| Type | Funnel Display, Funnel Sans, Geist Mono | Same. Replaces Barlow |
| Preview Bar, colour bar | On the LUME wrapper | Dropped. This is a client site with one palette |

Neutrals are shifted cool to sit with the navy. All of it is in the `:root` line at the top of `builder/trobexis.css`.

## Brand

- **Mark:** the old plane-in-a-cloud becomes one arc from a small start point to an amber dot. It keeps the cloud's dome and the line of flight. Files in `assets/brand/`.
- **Wordmark:** Trobexis in Funnel Display Medium.
- **Photos:** pale, quiet, amber as the only colour. Seven were generated with Figma AI for this pitch and live in the Figma file "Trobexis (Linehaul branch)" (`2lFGx9ZvFG4ULnGlAmiQwC`) at full size. The copies in `assets/photos/` are screen captures at about 1,125px wide, because the workspace couldn't download the originals. `ops` and `ship` are Linehaul's amber set.

## Pages

Home, Platform tour, Industries, Energy, Mining, Renewables, Marine, Partners, About, Our experts, Insights, Insight (article), Contact, Book a demo, Privacy (stub), Brand, 404.

| Trobexis page | Linehaul layout it uses |
|---|---|
| Industries, and each industry | Services, Service |
| Platform tour | Platform, plus the Company timeline for the seven modules |
| Partners | Company timeline rows |
| About, Our experts | Company |
| Insights, Insight | Articles, Article |
| Book a demo | Track |

Not carried over: Network, Lane, Case Studies, and the template-only utility pages.

## Where the copy came from

All claims come from the live site, rewritten in the Linehaul voice with Australian spelling. No figures, clients or quotes were invented.

Check these with Trobexis before anything goes live:

1. **Sample data.** The crew-change table, the map panel, the journal and the five handovers are made-up product data, labelled as sample data on the page.
2. **SOC 2, GDPR, ISO 27001.** The live site shows the three badges with dead links. The prototype repeats them in the footer and on Home.
3. **Amadeus article body.** The live article is lorem ipsum. The prototype has a short draft built only from facts on the Partners page. The other two articles have no body.
4. **Partner descriptions** are trimmed from the live Partners page. The MDXi text there is partly pasted from Amadeus, so it was rewritten from the one MDXi-specific sentence.
5. **Team roles** are as listed on the live Experts page. There are no portraits, so the cards show initials.
6. **Article dates** are from 2020. The third article has no date on the live site.
7. **Home has no testimonial.** Linehaul's customer quote became the partners panel, because Trobexis has no published quotes yet.
8. **Photos are AI-generated stand-ins.** Trobexis' own site and crew photography should replace them.

## Build

```
cd builder
npm i
pip install python-barcode playwright pillow
python3 trobexis.py     # writes ../trobexis-prototype.html
python3 check.py        # links, one h1 per page, labels, overflow at nine widths, screenshots to /tmp/shots
```

`trobexis.py` holds every page and all the copy. `style.css`, `pages.css` and `live.css` are Linehaul's, unchanged. `trobexis.css` holds the palette and the few new pieces. `build.py` is kept only for the dotted world map.

## Figma

`builder/figma/trobexis-builder-v1.0/` is a local Figma plugin that builds every frame, component and variable. See its README. `python3 figma/make.py` (from `builder/`) rebuilds it from `figma/frames.html`, and `node test.js` (from `builder/figma/`) runs it in a simulated Figma. `tokens.json` lists the variables and text styles.

## Not done yet

- The plugin hasn't been run in real Figma.
- The Webflow staging site (a brand new site, not the live one) hasn't been started. It needs a blank site first.
