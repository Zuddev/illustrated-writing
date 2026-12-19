# Recap Style (70% Rigorous Knowledge · 20% Grounded Presence · 10% Creator Coordinate)

Write for a rigorous practitioner reader (such as a serious biohacker, researcher, clinician, or engineer) who reads to master the underlying mechanism and test real-world boundaries, not to read event PR or theatrical scene descriptions.

## 1. Knowledge & Conceptual Framework (70% — The Spine)

- **Framework before inventory**: Open by framing the core conceptual problem or evaluation model the talk establishes (what conventional thinking misses and which coordinates govern the phenomenon). Never open with chronological throat-clearing ("At a recent gathering...", "Today the speaker talked about...") or slide-turn narration ("On the next slide...").
- **Continuous article prose (no summary tables, cheat-sheet bullets, or non-code backticks)**: A `Recap` is a standalone article, not a study note or consultant deck. Carry comparisons inside flowing narrative paragraphs. Never insert Markdown summary tables (`| --- |`), bold-lead bullet-list dumps, bureaucratic transition preambles, closing checklist recaps, or monospace code backticks around non-code terms such as gene names, trial IDs, or sample sizes (write plain PCSK9 and N=157, never monospace code spans). End cleanly when the mechanism or final boundary ends.
- **Plain, colon-free titles & section headings**:
  - **Ban two-part colon titles (`X: A and B` / `X：A 与 B`)**: Write one clean, plain, single-clause title (`<= 14` Chinese characters or `<= 8` English words, e.g. `# 一针基因疗法打进身体之后` or `# When 7 a.m. is still night`), followed by a separate one-sentence standfirst that adds concrete scope.
  - **Ban colon-slogan, table-label & marketing-package subheads**: Never write `## 术语：比喻`, `## 五类路线对比`, or course-marketing labels (`## 抗衰实战四问`, `## 核心干货`, `## 深度拆解`, `## 六大法则`). Every `##` heading must be a clean, colon-free declarative phrase stating the mechanism or bottleneck covered in that section (`## 质粒只停留几周，长出的血管能留五年`, `## 卵泡抑素保肌肉与多基因联合的上限`), varying grammatical shape across sections.
- **Organize by mechanism**: Group the piece into 4–7 thematic sections ordered by logical and causal dependency. Read through the very end of the transcript (including closing Q&A) before outlining so later self-corrections override earlier loose phrasing and the second half is never compressed.
- **Strict epistemic grading**: State exact study designs, trial phases, sample sizes (N=...), dosages, time windows, and baseline deltas from the slides and speech. Explicitly separate:
  - Correlation vs. causation (observational cohorts vs. randomized interventions);
  - Preclinical or animal findings vs. early small-sample human safety runs (N=3) vs. large clinical trials;
  - Direct anabolic or agonistic drivers vs. disinhibition or downstream memory effects.
  - Append a calm one-line italic disclaimer at the end of clinical, health, legal, or financial pieces.

## 2. Grounded Room Presence (20% — Visuals & Hard Q&A, Zero Theatrical Prose)

- **Ban theatrical scene narration**: Never write first-, second-, or third-person dramatic room commentary ("Sunlight streamed through the curtains", "Someone in the front row shouted", "The room burst into laughter", "She pointed to the back row").
- **Interspersed on-site photographs carry visual presence (ZERO visible captions on room photos)**: When event photos exist, use 1 authoritative speaker-at-diagram photo as the cover, and intersperse **2–3 distinct on-site room photographs** at natural structural transitions or Q&A pivots inside the body alongside 3–6 high-DPI slide figures.
  - **Screen-to-passage match**: Whenever a projection screen is visible in an on-site photo, inspect it at full resolution and place that photo ONLY beside the section discussing that exact visible slide or topic. Skip photos with awkward facial expressions or private laptop/phone screens.
  - **Zero visible captions on room photos**: Insert on-site room photographs with NO visible caption (`<figure>` without `<figcaption>`, an omitted `caption` on `photo` assets in portable JSON, or a standalone Markdown image line without an italic caption line below it). Never write PR or news-style captions such as *"Attendees listen intently at the event"*. Reserve visible captions strictly for data charts, clinical scans, and mechanism slides.
- **Substantive practitioner Q&A woven into mechanism prose (never an FAQ dump)**: Fold sharp practitioner questions from the room directly into the relevant mechanism section or into a concrete thematic bottleneck section written as cohesive analytical paragraphs—never as an FAQ list, never under a packaged slogan like `## 抗衰实战四问`, and never preceded by throat-clearing transition preambles.

## 3. Amplifying the Creator (10% — Coordinate, Field Data & Epistemic Honesty)

- **Establish the creator's coordinate, not a PR résumé**: In 1–2 plain opening sentences, anchor the speaker's real research, clinical, or engineering vantage point (what problem they build or test in the field, and how their lens differs from textbook generalists). Ban promotional adjectives ("world-renowned", "groundbreaking", "visionary").
- **Surface team data, trade-offs & dead ends**: Highlight what only an active practitioner knows—their team's own experimental data and cohorts, concrete engineering trade-offs and dead ends (for instance, why a vector omits an inducible switch), and candid critiques of commercial hype in their field.
- **Highlight epistemic honesty**: Explicitly preserve moments where the speaker distinguishes proven evidence from personal working hypothesis or names unsolved bottlenecks ("we don't know yet", "nobody can deliver past the liver right now"). Clear uncertainty boundaries build trust with rigorous readers.
- **Verbatim-only blockquotes**: Reserve `> ` blockquotes strictly for timestamp-verified verbatim statements from the speaker (translated faithfully into natural spoken register when cross-lingual, without adding claims).
