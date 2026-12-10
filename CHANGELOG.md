# Engine changelog

## 1.6.0 (10 Dec 2026), decided by Dr. Amri: a smaller YouTube taste
- The public taste page (index.html) now offers stage 1 only: its look-fors can be ticked, and the result is that stage's reading plus the offer of the full tool. The other stages (and the ground) are shown locked, with their names and questions but no look-fors.
- The taste carries no fixes, no overall score or band, no priorities, no layers or quadrant, and no printable checklist. The checklist PDFs are now written to dist/private (full tool only).
- New labels: tryStage, stageLocked, tasteIntro, tasteDescription, tasteOneLine. score() unchanged; full editions unchanged.

## 1.5.2 (10 Dec 2026)
- Optional `quadrant.hhRequires`: the top quadrant cell keeps its name only when that criterion is ticked; otherwise its `ready` variant (name and description, with views) is shown. Used by QuadOwn: "Ownership" needs o1 (asks for support first), else "Ready for ownership".
- score() unchanged for every tool without hhRequires: all five compared on 5,002 cases each against 1.5.1, no differences.

## 1.5.1 (10 Dec 2026), approved by Dr. Amri
- Optional `capTo` on a layer: the band level a layer cap holds at (default bandCap.maxBand - 1, as before). Used by LeadCTRM's readiness layer, so a team with one foundation open is held at "Set up, with gaps", not two levels down.
- score() unchanged for every tool without capTo: QuadLens, QuadFlow, KUD, LeadCTRM (capTo removed) and QuadOwn compared on 5,002 cases each against 1.5.0, no differences.

## 1.5.0 (10 Dec 2026), approved by Dr. Amri: one engine for all five tools
- Merges the two branches. The ground (from the QuadLens 1.1.0 branch, 7 Dec) is added to engine 1.4.0: a section with "ground": true is scored on its own, never in the band, cap, sections or top 3; ground block in results, ground bar in the panel, ground fieldset and card, dependency notes, ground strip on the printable checklist. In the taste edition the ground's first fix is shown only for foundation criteria, like any other.
- Fonts: Merriweather (headings) and Lato (body), matching sattaramri.com, embedded as Latin WOFF under the SIL Open Font License. DM Serif Display and Libre Franklin retired.
- Framework mark: tools/<id>/logo.svg, when present, is shown in the hero and on the printable checklist.
- Optional compact print (pdf.compact) for long checklists, used by QuadFlow to keep the two-page limit.
- Footer and rights line: "© Dr. A. Sattar Amri | All Rights Reserved" (no PhD). Byline spelled "Dr. A. Sattar Amri".
- score() unchanged: KUD, QuadFlow, LeadCTRM and QuadOwn compared on 5,002 cases each against 1.4.0, and QuadLens 1.2.0 against its 1.1.0 engine: no differences.

## 1.4.0 (20 Nov 2026), approved by Dr. Amri: the YouTube taste
- index.html is now the taste edition (`meta.edition: "taste"`). Results show the band, section readings, layers and quadrant in full, and the top three priorities. Only priority 1 shows its fix and why (`priorities.tasteShowFixes`, default 1); priorities 2 and 3 show "This priority and its fix come with the full tool." A taste line with WhatsApp and email buttons asks for the full tool.
- build.py: taste_edition() keeps fix and why only on foundation criteria (weight >= `priorities.tasteMinWeight`, default 3), in every view. Priority 1 is locked too when it isn't a foundation item.
- New labels: tasteLocked, tasteLine, tasteEnquiryText. The free edition code stays in build.py but is no longer written.
- score() unchanged: QuadLens, KUD, QuadFlow, QuadOwn and LeadCTRM each compared on 5,000 random cases against 1.3.0, no differences.

## 1.3.0 (20 Nov 2026), approved by Dr. Amri for QuadOwn
- Optional views (`extensions.views`): a "Who is ticking?" switch above the checklist. Each view has an id, a label, its own printable PDF (`pdf`) and optional `text` overrides (panelTitle, nextLevel). Any criterion, section, band or quadrant cell can carry `views.<id>` with its own text, fix, why, question, readings, name or desc; anything missing falls back to the base field. Ticks are kept when the view changes; shown results re-render in the new view. Off when `extensions.views` is absent.
- build.py: the free build strips weight-1 fixes and whys from every view; one printable PDF per view; `pdf.views.<id>` overrides PDF text; optional `pdf.scoreHint` line; optional `pdf.breakBefore` (section index for the page break, default half the sections).
- engine.css: styles for the view switch (pills, 44px targets, focus ring). checklist.css 1.1.0: the overview strip takes any number of boxes (3 boxes render exactly as before) and a `.scorehint` style.
- score() unchanged: QuadLens, KUD, QuadFlow and QuadOwn each compared on 5,000 random cases against 1.2.0, no differences. QuadLens, KUD and QuadFlow rebuilt on 1.3.0 for testing only: rendered pages identical apart from new element ids, checklist PDFs pixel-identical. Their published files stay on 1.2.0 until you choose to rebuild.

## 1.2.0 (20 Nov 2026), approved by Dr. Amri
- Related work shows its paragraphs and a "Research, limitations and references" button. The reference list and limitation box move to a separate static page, <id>-sources.html, built by build.py from the same data (no JavaScript, same fonts and styles).
- The tool page's data block keeps only each reference's id and short citation; full APA entries and the limitation are on the sources page only.
- Optional `related.sourcesUrl` overrides the default link (<id>-sources.html).
- New labels in shared/labels.json: sourcesBtn, sourcesNote, sourcesTitle, sourcesIntro, limitationsTitle, referencesTitle, backToTool.
- score() unchanged: QuadLens, KUD and QuadFlow each compared on 5,000 random cases against 1.1.0, no differences.

## 1.1.0
- Optional layer cap (capBelow, capName) for KUD Lesson Design.
