# Trobexis Builder v1.0

Builds the Trobexis design in Figma: 24 page frames, the components, the variables and the Start here page (cover, brand sheet, CMS spec, Open Graph card, favicon and webclip).

## Run it
1. Open the Figma file **Trobexis (Linehaul branch)** in the Figma desktop app. It already holds the seven generated photos, and the builder uses them at full size.
2. Plugins › Development › Import plugin from manifest › the `manifest.json` in this folder.
3. Plugins › Development › Trobexis Builder v1.0. It ends with "Trobexis: built N, skipped N, errors 0". Any errors are listed in a "Build report" frame on ✨ Start here.

It's safe to run twice: the second run skips everything it built. It works in a blank file too, using built-in copies of the photos at about 1,125px wide.

It has passed a simulated Figma (0 errors, and a second run that skips everything). It hasn't been run in the real one. If the build report shows errors, paste them back.

## What you get
- **📝 Pages:** Core pages (Home, Platform, Industries, Partners, About, Our Experts, Insights, Contact, Book a Demo), CMS templates (Industry, Insight) and Utility pages (404, Privacy Policy). Desktop 1440 beside Mobile 390, 200px apart.
- **🌐 Components:** Button, Field, Nav Link, Navbar, Footer, CTA, Tracker, Quote Bar, Mode Card, News Row, Office Card, icons and the mobile menu.
- **✨ Start here:** Cover, Foundations, Brand, CMS Collections, `og_image — Card`, `favicon — 32`, `webclip — 256`.

Fonts needed in Figma: Funnel Display, Funnel Sans and Geist Mono (all on Google Fonts). Missing ones fall back to Inter and the report says so.
