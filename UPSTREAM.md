# Upstream log

Fixes and learnings from the Trobexis build that should go back to `lume-linehaul` (design, prototype) or `webflow-factory` (pipeline). Nothing here has been sent upstream yet.

| Date | Change | Goes to | Note |
|---|---|---|---|
| 25 Dec | Stages step through on scroll | linehaul | CSS in `trobexis.css` is generic |
| 25 Dec | Space below the spec row | linehaul | Check Linehaul has the same gap first |
| 25 Dec | Top padding on `section_next` | check | Probably caused by a Trobexis override |
| 25 Dec | Hover and mobile menu specs | linehaul | See `webflow/NOTES.md` |
| 25 Dec | Map rendered with the font embedded | linehaul | |
| 25 Dec | `flatten.py`, `site.py`, builder traps, interaction recipes, publish checks | factory | |
| 26 Dec | `hub` cards: `min-height` not `height`, 46px code from 767px down, one column on phones | linehaul | Fixed heights clip any copy longer than the demo's; 480 to 767px had no overrides at all |
