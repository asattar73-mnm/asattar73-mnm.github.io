# Creations Toolkit standard

Version 1.5, 10 Dec 2026. Version 1.0 was approved with the QuadLens pilot; 1.1 adds the layer cap approved for KUD Lesson Design; 1.2 moves references and limitations to a separate sources page; 1.3 adds views (one tool, two audiences) for QuadOwn; 1.4 turns the public page into a taste of the paid tool; 1.5 merges the QuadLens ground into the one engine, moves every tool to the sattaramri.com fonts and adds a framework mark to each page. Reference tool: QuadLens 1.2.0. Reference engine: 1.5.0. This file overrides the Project instructions wherever the two conflict.

Every framework tool (QuadLens, QuadFlow, KUD Lesson Design, LeadCTRM, QuadOwn and later ones) is built from one shared engine and one data file per tool. A new tool changes data, never the engine.

## 1. Page structure

Nine blocks, in this order:

| # | Block | Content |
|---|---|---|
| 1 | Hero (navy) | Framework mark, brandline, serif headline with one gold word, lead paragraph, one tile per section, buttons: PDF, use online, YouTube |
| 2 | Framework overview | One card per section (kicker, letter, name, guiding question, 3 or 4 points); optional blocks of type table, flow or note |
| 3 | Interactive checklist | One fieldset per section; sticky navy panel with live counts and bars, "Show my results", "Clear all ticks" |
| 4 | Results | Hidden until "Show my results"; the four feedback layers (section 4) |
| 5 | Enquiry line (free only) | One line under the priorities, WhatsApp and email buttons |
| 6 | Family | A card for every tool, current tool outlined in gold |
| 7 | Related work | His framework presented as his, related research acknowledged, and a "Research, limitations and references" button to `<id>-sources.html` |
| 8 | About | Photo with gold border, bio (paragraphs split on a blank line) |
| 9 | Contact and footer | Navy contact band; footer with "© Dr. A. Sattar Amri \| All Rights Reserved" and links to every other tool, Teacher's Lighthouse and the business card |

Separate sources page (`<id>-sources.html`, engine 1.2.0): navy hero with a "Back to the checklist" button, the limitation box under a Limitations heading, the APA 7 reference list, and the footer. Static HTML, no JavaScript, same fonts and styles. The short (Author, Year) citations stay on the "Why" lines of the tool page.

## 2. Visual system

### Colors

| Token | Hex | Use |
|---|---|---|
| --navy | #0E1B3D | Hero, panel, band card, contact, footer |
| --navy-soft | #1C2B55 | Progress track on navy |
| --navy-line | #3A4A78 | Borders on navy |
| --gold | #F2C14E | The single accent: headline word, letters, bars, primary buttons |
| --gold-deep | #B8861B | Borders, focus ring, section bars in results (3.1:1 on ivory: never body-size text) |
| --gold-text | #8A6410 | Small gold text on light backgrounds (5.4:1) |
| --ivory | #FBF8F1 | Page background |
| --paper | #FFFFFF | Cards, fieldsets |
| --ink | #18213A | Body text (15.0:1 on ivory) |
| --muted | #5A6278 | Secondary text (5.7:1 on ivory) |
| --line / --line-soft | #E4DED0 / #F0EBDF | Borders, row dividers |
| --on-navy / --on-navy-muted | #DDE1EA / #C9CEDB | Text on navy |

### Type

Merriweather (bold) for headings, legends, letters and big numbers; Lato 400 and 700 for everything else, 17px body, line height 1.6. Both match sattaramri.com and are embedded in every file as Latin-subset WOFF under the SIL Open Font License. Each tool shows its framework mark (tools/<id>/logo.svg) in the hero and on the printable checklist. Sentence-case headings. Prose width 66ch.

### Shape and spacing

Container 1040px, 20px side padding, 64px section padding (48px under 560px). Radius: 12px cards, 10px tiles, 8px buttons, 999px pills and bars. Buttons: gold filled, gold outline, navy filled, navy outline; 12px by 20px padding, 2px border.

## 3. Interaction

1. Native checkboxes in label rows; whole row tappable, at least 44px high.
2. Panel shows live numbers only ("8 of 21 in place", one bar per section). No advice before "Show my results".
3. "Show my results" renders Results, scrolls to it and moves keyboard focus to its heading.
4. A tick changed after results shows a notice with "Update my results"; no silent re-scoring.
5. "Clear all ticks" needs a second tap within 4 seconds; no browser dialogs.
6. Under 820px: one column, plus a sticky bottom bar with the count and "Show my results".
7. Fieldset and legend per section, 3px focus ring, only the counter is aria-live.
8. Ticks live in memory only. Nothing is stored or sent; a refresh clears the checklist.
9. Logical CSS properties throughout, so dir="rtl" flips the layout for Arabic.
10. No JavaScript: a noscript line links the printable PDF.

## 4. Feedback model

Results, in order:

1. Band: percentage of criteria met, band name and one sentence. Default ranges 0, 40, 65, 85. Cap: if any section is below 40%, the band cannot go above band 2. Ranges and cap live in the data.
2. Section results: met/total, bar, and one reading chosen by the section's percentage: none (0), low (under 50%), mid (50 to 99%), full (100%).
3. Top 3 priorities. Each criterion carries a weight: 3 = foundation (others in its section depend on it), 2 = high leverage, 1 = refinement. Unticked criteria rank by weight (high first), then section percentage (weakest first), then section order, then criterion order. Nothing ticked: one first step only. Everything ticked: the tool's next-level challenge.
4. Full fix list (full version only): every unticked criterion with its fix, grouped by section; "Download my results" prints results, date and ticked items only.

Extension hooks (data-driven, off when `extensions` is empty):
- `layers`: criteria carry `tags`; each layer counts met/total over its tag and shows a reading. For the LeadCTRM M layer across C, T and R, the KUD Safety check and the QuadFlow Transitional flow.
- Layer cap (engine 1.1.0): a layer with `capBelow` (a percentage) holds the band at `bandCap.maxBand - 1` when the layer is below it, exactly like a weak section. `capName` is the short name used in the cap note. Off unless a layer sets `capBelow`; KUD and QuadFlow use capBelow 40.
- `ground` (merged in 1.5.0): a section with `"ground": true` is scored on its own and never counted in the band, cap, section results or top 3. Conducive when every ground criterion is met; otherwise the report adds "Fix the ground first" with the highest-weight open ground criterion. Optional `dependsOn` {criterion id: ground criterion id} adds a note to a priority when both are open. QuadLens, QuadFlow and KUD stand on the classroom ground (social learning environment); LeadCTRM and QuadOwn get a staff ground (to be written).
- `quadrant`: two tagged axes, each "high" at or above its threshold; cells hh, hl, lh, ll (first letter = x axis). For QuadOwn: x = support, y = accountability, threshold 71 (5 of 7); hh Ownership, hl Dependence, lh Compliance, ll Drift.
- `views` (engine 1.3.0): a "Who is ticking?" switch for a tool with two audiences. Options carry id, label, pdf and optional text overrides (panelTitle, nextLevel). Criteria, sections, bands and quadrant cells may carry `views.<id>` with their own text, fix, why, question, readings, name or desc; missing fields fall back to the base. Ticks survive a switch; scoring never depends on the view. QuadOwn uses leader (default) and teacher.

Voice: an experienced school leader talking to a colleague. Direct, warm, specific; every reading ends in an action.

## 5. Data schema

All user-facing text sits in `<script type="application/json" id="tool-data">`, separate from the engine. Every text field is `{"en": "..."}`; an `"ar"` key can be added later and the engine falls back to `en`.

Sources merged by the build:
- `tools/<id>/<id>.data.json`: the tool's own content (template: tools/quadlens/quadlens.data.json).
- `shared/labels.json`: every button, heading and note; a tool may override a label in its own `labels` block.
- `shared/family.json`: family cards and footer links, shared by all tools.
- `shared/assets/`: fonts, their licenses, photo.jpg (400px wide).

Top-level keys: `meta` (id, name, lang, dir, pageTitle, ogTitle, pageDescription), `links` (youtube, card), `hero`, `overview[]`, `checklist`, `sections[]` (id, letter, name, question, overview{kicker, points[], key?, tag?}, readings{none, low, mid, full}, criteria[]{id, weight, code?, tags?, text, fix, why{en, cite[]}}), `bands[]` (min, name, desc), `bandCap`, `priorities` (count, freeMinWeight), `nextLevel`, `related` (title, paragraphs[], limitation), `references[]` (id, short, apa with *italic* markers), `about`, `contact`, `pdf`, `labels`, `extensions`.

Build note (1.2.0): the tool page's data block keeps only `id` and `short` for each reference, and drops `related.limitation`; the full entries go to the sources page only. Write the limitation without a leading "Limitations:", because the page gives it a heading. `related.sourcesUrl` overrides the default link.

Placeholders: `{word}` in the headline marks the gold word; `{n}`, `{total}`, `{tool}` and similar are filled by the engine. A string of prose found in engine.js is a bug.

## 6. Taste and full versions

| | Full ([id]-full.html) | Free (index.html) |
|---|---|---|
| Band, sections, top 3 | Yes | Yes, same ranking |
| Full fix list | Yes | No |
| Download my results | Yes | No |
| Enquiry line | No | Yes |
| Robots | noindex, nofollow | index, follow |
| On GitHub | Never | Yes |

The build keeps every criterion and weight in the free file but removes `fix` and `why` from criteria below `freeMinWeight` (2). A weight-1 criterion that ranks in the free top 3 shows "The fix for this one is in the full action report." Trade-off: anything the free page can show is readable in its source; encoding does not protect text. About 60% of fixes are visible in the QuadLens free page, 75% in KUD's, 68% in QuadFlow's and 72% in QuadOwn's (26 of 36 across both views).

## 7. Files and folders

Tool ids: lowercase, hyphen-free: quadlens, quadflow, kud, leadctrm, quadown.

Private working folder (never pushed):

```
creations-toolkit/
  engine/   template.html  engine.css  engine.js  checklist.css  build.py  VERSION  ENGINE-1.4.0.sha256  CHANGELOG.md
  shared/   labels.json  family.json  assets/ (dmserif.woff, franklin-var.woff, OFL files, photo.jpg)
  tools/<id>/   <id>.data.json  CHANGELOG.md
  dist/public/<id>/    index.html  <id>-checklist.pdf  <id>-sources.html  → copy to GitHub
  dist/private/<id>/   <id>-full.html  <id>-checklist.html  → never on GitHub
```

Public URL pattern: asattar73-mnm.github.io/<id>/ holding index.html, <id>-checklist.pdf and <id>-sources.html only. A tool with views has one PDF per view instead (QuadOwn: quadown-checklist-leader.pdf, quadown-checklist-teacher.pdf).

Build: `python3 engine/build.py <id>` (needs Python 3 and Google Chrome for the PDF).

## 8. Self-contained rule

Each HTML file inlines its CSS, JS, data, fonts and photo. No external libraries, fonts, trackers, analytics, network or AI calls. Only ordinary links leave the page. Moving to School Improvement OS means copying the file.

## 9. Printable checklist

A4, two pages at most, built from the same data: navy header, the first overview "table" block as a strip of boxes, an optional score hint, sections split evenly over the two pages (or at `pdf.breakBefore`) with a tick box per criterion and a "__ / n" count, a reflection box, credit and rights lines.

## 10. Writing rules

American spelling. Framework and section names exactly as written. No em dashes, no Title Case, no filler or stock AI words (delve, pivotal, robust, foster, leverage, seamless). Use "assess" for what students do with criteria and their work. Never invent statistics, studies or quotes.

## 11. How to build the next tool (for a fresh chat)

1. Read this file, the framework document, and the reference files in 3-source/ of the latest creations-toolkit-package zip (1.4: engine/, shared/, tools/quadlens/, tools/kud/, tools/quadflow/, tools/quadown/). KUD and QuadFlow show a layer with a cap; QuadOwn shows the quadrant and views.
2. Unzip the source into a working folder. Copy tools/quadlens/quadlens.data.json to tools/<id>/<id>.data.json as the template. Do not edit any file in engine/.
3. Gate 1: write sections and criteria from the framework document, each with a fix and a weight. Present Section | Criterion | Fix | Weight, the differences from the existing checklist, and any needed `extensions` entry (layers or quadrant). Stop for approval.
4. Gate 2: research a "why" for every criterion, open and confirm each source, write APA 7 references, mark gaps "no verified source". Stop for approval.
5. Fill bands, readings, overview, next-level challenge, related work, about, contact and pdf blocks in the data file.
6. Run `python3 engine/build.py <id>`.
7. Quality checks:
   - scoring cases (all, none, one section empty, random mix, plus quadrant or layer) run through the engine's `score()` with Node;
   - every fix read for "next lesson or next week";
   - `sha256sum -c engine/ENGINE-1.4.0.sha256` must pass (any engine change needs approval, a new version number and a changelog);
   - free index.html searched for every weight-1 fix (must be absent);
   - renders at 390px and 1280px compared with QuadLens;
   - PDF pages viewed and criteria text matched;
   - every cite id resolves to a reference, and the sources page lists every reference in APA 7 order;
   - every text field has an "en" key.
8. Offer an editable copy of the page text for review, apply approved edits to the data file, rebuild, and deliver. Publishing is Dr. Amri's job.

## 12. Open items

- Family and footer links use asattar73-mnm.github.io/leadctrm/ and /quadown/ as placeholders. The real addresses are decided when those pages are built; then update shared/family.json and rebuild every tool.
- The existing LeadCTRM page stays live until LeadCTRM is rebuilt on this engine.

- shared/family.json now lists QuadOwn "For leaders and teachers"; its intro still says two frameworks work at leadership level. The other tools pick this up when rebuilt.
- Overview "flow" steps are plain strings, not {"en"} objects; they need an engine change before an Arabic version.

Resolved 20 Nov 2026: the QuadLens contact line is confirmed as written.

Changed 20 Nov 2026 (engine 1.1.0): optional layer cap added for KUD Lesson Design. QuadLens rebuilt on 1.1.0; its scoring is identical (5,000 random cases compared) and its data block is unchanged.

Changed 20 Nov 2026 (engine 1.2.0): references and limitations moved to `<id>-sources.html`, linked from Related work. QuadLens, KUD and QuadFlow rebuilt; scoring identical to 1.1.0 for all three (5,000 random cases each).

Changed 20 Nov 2026 (engine 1.3.0): views added for QuadOwn. Scoring identical to 1.2.0 for QuadLens, KUD, QuadFlow and QuadOwn (5,000 random cases each); the other three tools render identically and are not yet rebuilt.

Changed 20 Nov 2026 (engine 1.4.0): the public index.html is now the YouTube taste, replacing the free version. Section 6 reads as follows wherever it conflicts:
- Taste (index.html): band, section readings, layers and quadrant, top three priorities; only priority 1 shows its fix and why; priorities 2 and 3 are locked; the taste line with WhatsApp and email buttons asks for the full tool. The source carries fixes only for weight-3 criteria (QuadLens 5 of 21, KUD 5 of 20, QuadFlow 5 of 22, QuadOwn 5 of 18 per view, LeadCTRM 4 of 25). In random tests priority 1 shows its fix 83 to 88% of the time; otherwise it is locked too.
- Full ([id]-full.html): unchanged; the paid product.
- The printable PDF stays free. LeadCTRM is now built on the engine; its old page can be replaced.
