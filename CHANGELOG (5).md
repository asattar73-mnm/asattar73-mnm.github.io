# QuadLens changelog

## 1.2.1 (10 Dec 2026)
- cl3 matches QuadFlow a2 (Dr. Amri's decision): the teacher gives the success criteria first, links them to product quality and feedback, then builds them with students as the class is trained. Added Andrade, Du & Mycek (2010).
- Rebuilt on engine 1.5.0 (Merriweather and Lato, QuadLens mark, footer without PhD).

## 1.2.0 (8 Dec 2026), one set of practices with LighthouseTNA
- The 22 lens look-fors now follow the LighthouseTNA practices in order: cl1-cl6 = 1.1-1.6, sc1-sc5 = 2.1-2.5, ce1-ce5 = 3.1-3.5, ce6 = the 4C skill, afl1-afl5 = 4.1-4.5. The checklist and the app now diagnose the same practices.
- Removed look-fors that contradicted the task-first model: worked example before students start (old cl3), short chunks followed by practice (old ce4), one focus without switches between tasks (old ce5), plus wait time, No Opt Out and cold call items.
- Added: task-first start, objective elicited from the task, success criteria built with students, gaps diagnosed from evidence, enabling activities only for students with the gap, worked examples after real effort, purposeful movement (Task Switching Dynamics), one collaborative product, the learning product, feedback acted on in the lesson, teacher-guided to peer to self-assessment, revisiting the objective.
- Weights: 3 = cl1, cl3, sc2, ce1, afl1; 1 = cl5, cl6, sc5, ce4, afl5; the rest 2.
- Ground dependencies now: sc5 and ce2 on g1, ce3 and afl4 on g4.
- Lens overview points, section readings, next-level challenge, related work and limitation rewritten to match.
- References: added Schwartz & Bransford (1998), Sinha & Kapur (2021), Wisniewski et al. (2020), Wiggins & McTighe (2005), each DOI checked on Crossref; dropped Atkinson et al. (2000), Fiorella & Mayer (2014), Lemov (2015), Marsh (2023), Rowe (1986), Rubie-Davies (2007), no longer cited.
- "practised" corrected to "practiced" (American spelling rule).
- 8 Dec 2026 review by Dr. Amri: wording of cl1-cl4, cl6, sc1-sc4, ce1, ce4-ce6, afl1, afl3 and afl5 revised (task named as "Our task today is...", objective elicited from an engaging starter, KUD as three-dimensional learning design, support from teacher or peers, scaffolds as tools not ends, refinement allowed as homework, exit ticket). ce6 changed from one named 4C skill to 4C skills grown deliberately throughout the lesson, never as a separate activity.
- Engine unchanged (1.1.0 hashes pass). Printable checklist still two A4 pages.

## 1.1.0 (7 Dec 2026), the ground
- Built on engine 1.1.0 (hashes in engine/ENGINE-1.1.0.sha256).
- Lens 3 gains ce6: one 4C skill named for the lesson (critical thinking, collaboration, communication or creativity), seen during the productive task. Lens practices: 22 (6+5+6+5).
- New ground section G, the social learning environment: g1 Safe to try, g2 Belonging, g3 Class code and routines, g4 How we work together, g5 Digital citizenship. Reported beside the lenses as Conducive / Not yet conducive; never counted in the band, the section results or the top 3.
- Not yet conducive: the report adds "Fix the ground first" with the highest-weight open ground practice.
- Dependency notes on a priority when both it and its ground practice are open: sc5 and ce2 on g1, afl4 on g4, ce5 on g5.
- Seven new references (Banas et al., 2011; Durlak et al., 2011; Goodenow & Grady, 1993; Korpershoek et al., 2016, 2020; Ribble, 2015; Steuer et al., 2013).
- Printable checklist: ground strip after Lens 4, a ground note on page 1, three-column reflection. Still two A4 pages.

## Engine 1.1.0 (7 Dec 2026), approved addition: ground
- score(): a section with "ground": true is left out of total, band, cap, sections and priorities; result.ground {met, n, pct, reading, conducive, first} and result.deps from the section's "dependsOn".
- Rendering: lens-only hero tiles, wide ground card, gold-edged ground fieldset, ground line and bar in the panel, ground block after the band, dependency note on priorities.
- build.py: ground printed after the lens sections; optional pdf.groundNote; spacing tightened only when a ground exists.
- New shared labels: groundPanel, groundConducive, groundNotYet, groundMeta, groundFirst, groundNote, depNote.
- Tools without a ground score exactly as on 1.0.0 (500 random cases compared, 0 differences). template.html unchanged.

## 1.0.0 (20 Nov 2026), approved pilot and reference tool
- Built on engine 1.0.0 (hashes in engine/ENGINE-1.0.0.sha256).
- 21 look-fors in four lenses: 20 from Gate 1, plus CL6 (real-life context and prior knowledge) added in the text review.
- 17 references after Gate 2 and the text review (Abrami et al., 2015; Fiorella & Mayer, 2014; Frey et al., 2018 added).
- Engine changes made during the pilot, before approval: About bio split into paragraphs on a blank line.
- Layers and quadrant hooks are part of engine 1.0.0, tested with sample data, and switched off for QuadLens.
