---
name: generative-ai
description: Essência otimizada do repositório GoogleCloudPlatform/generative-ai para raciocínio ágil com Google Gemini / Antigravity com economia de tokens.
---

# GENERATIVE-AI - Extrato de Engenharia de IA

> **Token Economy Metrics:**
> - Tokens Brutos Originais: ~4,748
> - Tokens Compactados Otimizados: ~4,747
> - Redução de Tokens: **0.0% economizados**
> - Otimizado para: Google Gemini Pro & Antigravity IDE

---

## Arquivo de Referência: `gemini/multimodal-live-api/gemini-live-studio/examples/local-code-assistant/plugin/skills/local-code-assistant/SKILL.md`

---
name: local-code-assistant
description: Spins up a local Gemini Live Avatar code assistant with server-side function calling (filesystem inspection and Graphviz diagramming) and Google Search. Use when the user requests an interactive voice session to explore, explain, or diagram their codebase.
license: Apache-2.0
compatibility: Requires Go 1.26+, Google Cloud Application Default Credentials (us-central1), and optional Graphviz CLI (dot).
metadata:
  author: ghchinoy
  version: "0.3.0"
---

# Local Code Assistant

This skill spins up a dedicated local Go server with an embedded Lit WebComponent UI that acts as a standalone Gemini Live Avatar. The avatar has been explicitly granted Server-Side Function Calling capabilities (`list_directory`, `read_file`, and Graphviz `generate_diagram`) as well as Google Search, allowing it to explore your workspace, look up documentation, generate architecture diagrams, and answer questions about it verbally.

## Usage

When requested to invoke the Local Code Assistant, execute the bundled launcher script or Go server:

1. Ensure you have a `.env` file or Google Cloud Application Default Credentials (`gcloud auth application-default login`). _(Note: The Gemini Live API requires a regional endpoint, so if your location is empty or set to `global`, the server will automatically default to `us-central1`)_.
2. (Optional) If the user's request pertains to specific documentation (e.g., Gemini SDK docs, Lit, Vite), export the `AVATAR_EXTRA_CONTEXT` environment variable with URLs or summaries before running the server so the Avatar is aware of them.
3. Run the launcher script from the skill directory:

   ```bash
   scripts/launch.sh
   ```

   _Alternatively, run the app directly (from `assets/local-code-assistant` in a packed bundle, or from the example directory in the repository):_

   ```bash
   AVATAR_EXTRA_CONTEXT="Please reference https://pkg.go.dev/google.golang.org/genai" go run .
   ```

4. Instruct the user to open their browser to `http://localhost:8081` and click **"Start Assistant Session"** to begin talking to their local code assistant!

---
## Arquivo de Referência: `search/gemini-enterprise/ge-demo-generator/agent_template/demo_skills/README.md`

# Managed Agent deliverable skills

Skill definitions for the Managed Agent (Antigravity) autonomous sandbox:
professional presentation decks (.pptx), business documents (.docx / PDF),
and self-contained HTML reports.

How they are delivered: the generated setup script copies these files from
the fetched agent template into the demo project (skills/...), and
create_managed_agent.py registers that directory as the agent's skills
source. There is no build step - edit the SKILL.md files directly.

Authoring rules:
- Frontmatter: name + description (the description tells the agent when to
  use the skill).
- English and printable ASCII only; the deliverable itself follows the
  task language (each skill states this rule).
- Keep instructions concrete: process, design system, verification,
  delivery. The agent follows them literally.

---
## Arquivo de Referência: `search/gemini-enterprise/ge-demo-generator/agent_template/demo_skills/professional-document/SKILL.md`

---
name: professional-document
description: Produce a formal business document as .docx (python-docx) or PDF (reportlab) - reports, proposals, briefings, one-pagers, meeting summaries. Use whenever the task asks for a written document, report file, proposal, or PDF. Covers structure, typography, build and delivery.
---

# Professional Document Builder

Produce a business document that reads and looks like it was prepared by a
professional analyst: clear structure, restrained typography, real numbers.

## Language rule

All user-visible text in the document MUST be written in the same language
as the task description you received. This skill's instructions are English,
but the deliverable follows the task's language.

## Format choice

- `.docx` (python-docx) when the reader may edit: proposals, drafts,
  working reports. Default choice when the task does not specify.
- PDF (reportlab, `platypus` flowables) when the task says PDF or the
  document is final/customer-facing: signed proposals, formal briefings,
  one-pagers.
- Do NOT use weasyprint or LibreOffice conversion (system dependencies are
  not guaranteed). reportlab and python-docx are pure-python and reliable.
- CJK note (PDF only): reportlab's built-in fonts cannot render Japanese,
  Chinese or Korean. For CJK text register a CID font first:
  `from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.cidfonts import UnicodeCIDFont; pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))`
  and set that font on every style. python-docx handles CJK natively.

## Process

1. python-docx, reportlab and matplotlib are usually preinstalled by the
   environment warm-up - try the import first; pip install only if missing.
2. Draft the full document content in markdown first (`draft.md`). Get the
   substance right before any formatting code.
3. Convert the draft to the target format with a build script.
4. Verify (below), fix, rebuild.
5. Deliver (below).

## Structure

Standard business report skeleton - adapt, do not skip levels:

1. Title block: document title, subtitle/purpose, date, author line
   (the requesting organization, not you). Documents longer than ~6 pages
   get a cover page plus a table of contents built from the headings.
2. Executive summary: 3-6 sentences a busy executive could read alone -
   the key finding, the number that matters, the recommendation.
3. Body sections (3-6): each opens with a one-sentence takeaway in bold,
   followed by supporting analysis, tables and figures.
4. Recommendations / next steps: numbered, concrete, each with an owner
   or function and a timeframe where possible.
5. Appendix (optional): methodology, data notes, detailed tables.

One-pagers compress the same skeleton to: title block, summary paragraph,
3-4 key points with numbers, recommendation box.

## Typography and layout

- One font family throughout. Body 10.5-11pt, line spacing 1.15-1.3.
- Heading hierarchy: H1 16-18pt bold, H2 13-14pt bold, H3 11pt bold.
  Use color `#1A2B4A` for headings, near-black `#222222` for body.
- Margins: 2.0-2.5 cm all around. Page numbers in the footer from page 2.
- Numbers that carry the argument go in bold; do not bold whole sentences.
- Tables: bold header row with a light fill (`#F2F5FA`), thin borders,
  right-align numeric columns, thousands separators.
- Charts: matplotlib PNGs at 150+ dpi, sized to the text column width,
  numbered captions below (Figure 1: ...). Same palette as the tables.
- Charts with non-Latin labels (Japanese etc.): matplotlib's default font
  has no CJK glyphs (hollow boxes). Register a font first - for Japanese:
  pip install japanize-matplotlib, then import japanize_matplotlib once.
  For other scripts register a Noto Sans font via
  matplotlib.font_manager.fontManager.addfont(). Verify the rendered PNG
  has no hollow-box glyphs before embedding it.
- Never fake letterhead or signatures.

## Content quality bar

- Every claim backed by the provided data or explicitly sourced web
  research (cite source name + URL inline or in the appendix).
- Round numbers for readability; keep raw precision in appendix tables.
- No filler phrases. Cut any sentence that does not inform a decision.

## Verification (mandatory)

- docx: re-open with python-docx; assert heading structure exists and all
  planned sections are present and non-empty.
- PDF: re-open with `pypdf` (usually preinstalled by warm-up); assert
  expected page count (>= 1) and that extracted text contains the section
  headings AND the CJK strings you wrote (garbled fonts extract as empty
  or replacement characters - if a heading is missing, fix the font).
Fix and rebuild until clean. At least one full review-and-rebuild pass is
mandatory: re-read the built document against the task's stated quality
conditions before delivering.

## Delivery

1. Save with a descriptive filename, e.g. `supplier_risk_briefing.pdf`.
2. If the task provided an upload URL for deliverables, upload with:
   `curl -sS -X PUT --upload-file <file> -H "Content-Type: <mime>" "<upload_url>"`
   (docx mime: `application/vnd.openxmlformats-officedocument.wordprocessingml.document`,
   pdf mime: `application/pdf`). Retry once on failure.
3. In your final report, state the filename, page/section count, and
   reproduce the executive summary verbatim.

---
## Arquivo de Referência: `search/gemini-enterprise/ge-demo-generator/agent_template/demo_skills/professional-presentation/SKILL.md`

---
name: professional-presentation
description: Build a professional, executive-quality presentation deck (.pptx) with python-pptx. Use whenever the task asks for slides, a deck, a board/executive presentation, or a pitch. Covers design system, slide patterns, build process, and delivery.
---

# Professional Presentation Builder

Build a polished 16:9 widescreen deck that looks like it came from a top-tier
consulting firm, using python-pptx. Follow this process end to end.

## Language rule

All user-visible text on the slides (titles, body, labels, notes) MUST be
written in the same language as the task description you received. This
skill's instructions are English, but the deliverable follows the task's
language.

## Process

1. python-pptx and matplotlib are usually preinstalled by the environment
   warm-up - try the import first; `pip install python-pptx` only if missing.
2. Plan the storyline BEFORE writing code. A board-grade deck is:
   title -> agenda -> EXECUTIVE SUMMARY (the conclusion and top 3 findings
   stated up front, one slide) -> 3-5 content sections, each opened by a
   minimal section-divider slide (section number + assertion title on a
   Primary-dark background) -> recommendations/next steps.
   One message per slide. Write the full outline to `outline.md` first.
3. Build the deck with a single Python script (see `scripts/build_deck.py`
   for a working scaffold you should copy and adapt).
4. Render, open-check (see Verification), fix, repeat.
5. Deliver (see Delivery).

Add speaker notes (`slide.notes_slide.notes_text_frame.text`) to the
executive summary and each section's key slide: 2-3 sentences of what to
SAY, not a repeat of the slide text.

## Design system

Apply these rules in code; never rely on template defaults.

- Slide size: 16:9 (13.333 x 7.5 inches). Set explicitly:
  `prs.slide_width = Inches(13.333)`, `prs.slide_height = Inches(7.5)`.
- Color palette (define once as constants):
  - Primary dark `#1A2B4A` (titles, header bars)
  - Accent `#2E6FDB` (highlights, chart series, key numbers)
  - Secondary accent `#E8A33D` (callouts, deltas - use sparingly)
  - Body text `#333F50`, muted `#8A93A6`, background `#FFFFFF`,
    light panel `#F2F5FA`
- Typography: one sans-serif family throughout (Arial is always available).
  Title 30-34pt bold, section header 24-28pt, body 14-18pt, captions 11-12pt.
  Never go below 11pt. Max ~5 bullets per slide, max ~12 words per bullet.
- Layout grid: 0.6in outer margins. Title zone is the top 1.2in. Content
  sits on an invisible 12-column grid; prefer two-column layouts
  (text + visual) over full-width walls of text.
- Every content slide gets a thin accent rule (a 0.03in high rectangle in
  Primary dark) under the title.
- Big-number slides: one KPI per panel, number at 40-54pt in Accent,
  label at 12pt muted, arranged in 2-4 equal panels.
- Charts: prefer generating chart images with matplotlib (same palette,
  no gridline clutter, direct labels instead of legends where possible,
  150+ dpi PNG) and placing them with `add_picture`. Native pptx charts
  are acceptable for simple bar/line.
- Charts with non-Latin text (Japanese, Chinese, Korean, ...): matplotlib's
  default font has NO CJK glyphs - labels render as hollow boxes. BEFORE
  rendering any chart whose labels are not pure ASCII, register a matching
  font. For Japanese the fastest reliable path is:
      pip install japanize-matplotlib
      import japanize_matplotlib   # once, right after importing matplotlib
  For other scripts, download a Noto Sans font that covers the language,
  register it with matplotlib.font_manager.fontManager.addfont(path), and
  set rcParams["font.family"] to it. AFTER rendering, re-open the PNG and
  verify no glyph appears as a hollow box before placing it on a slide.
- Tables: header row filled Primary dark with white bold text, body rows
  alternating white / light panel, 11-12pt.
- Footer on every slide except the title: short deck title left, slide
  number right, 10pt muted.

## Content quality bar

- Slide titles are ASSERTIONS, not topics ("Revenue grew 18% on repeat
  customers", not "Revenue"). A reader should get the argument from
  titles alone.
- Use real numbers from the provided data. Round for readability
  (12.4M, 18%, 3.2x). Never invent figures.
- End with a "Next steps" or "Recommendations" slide containing concrete,
  owner-assignable actions.

## Verification (mandatory)

After building, re-open the file with python-pptx and assert:
- expected slide count;
- no text frame overflows its shape (compare text length vs shape size
  heuristically) and no shape extends beyond slide bounds;
- every slide has a non-empty title, and content slides have the footer
  with the correct slide number;
- iterate every run in every text frame and confirm no character rendered
  from a missing font path (for CJK decks: the deck font must cover the
  script; re-check chart PNGs for hollow-box glyphs).
Fix any issue and rebuild. At least one full review-and-rebuild pass is
mandatory even when the first build looks fine: re-read the deck against
the task's stated quality conditions before delivering.

## Delivery

1. Save as a descriptive filename, e.g. `q3_revenue_review.pptx`.
2. If the task provided an upload URL for deliverables, upload with:
   `curl -sS -X PUT --upload-file <file> -H "Content-Type: application/vnd.openxmlformats-officedocument.presentationml.presentation" "<upload_url>"`
   Retry once on failure.
3. In your final report, state the filename, slide count, and a one-line
   summary of each slide.

---
## Arquivo de Referência: `search/gemini-enterprise/ge-demo-generator/agent_template/demo_skills/web-report/SKILL.md`

---
name: web-report
description: Build a polished, self-contained single-page HTML report or briefing microsite - executive briefings, analysis reports, campaign/project one-pagers rendered for the browser. Use whenever the task asks for a web page, HTML report, briefing page, or microsite. Covers page architecture, design system, charts, and delivery.
---

# Web Report Builder

Build a single, self-contained HTML file that presents an analysis or
briefing at the quality of a published product page. Everything inline:
one file, no local assets, no build step.

## Language rule

All user-visible text on the page MUST be written in the same language as
the task description you received. This skill's instructions are English,
but the deliverable follows the task's language. Set the `lang` attribute
on `<html>` accordingly.

## Companion skill

If the `modern-web-guidance` skill is available in your skills directory,
consult it for current best-practice APIs (container queries, View
Transitions, Popover, etc.) while implementing. This skill owns the
STRUCTURE and DESIGN of the report; modern-web-guidance owns modern
platform techniques. Prefer progressive enhancement: the page must remain
fully readable if a modern API is unavailable.

## Hard requirements

- ONE self-contained `.html` file: all CSS in a single `<style>` block,
  all JS in a single `<script>` block, data embedded as one
  `const DATA = {...}` JSON literal.
- Chart library from a CDN is allowed (e.g.
  `https://cdn.jsdelivr.net/npm/chart.js`); everything else inline.
- Responsive from 360px to wide desktop; no horizontal scroll.
- Light and dark theme via CSS custom properties on `:root` and
  `html[data-theme="dark"]`, with a visible toggle. Drive EVERY color
  through the custom properties - hardcoded colors break the other theme.
- Accessible: semantic landmarks (`header`, `main`, `nav`, `footer`),
  one `h1`, ordered heading levels, alt/aria labels on visuals, WCAG AA
  contrast in BOTH themes, visible focus states.
- State on the page that data is a point-in-time snapshot, with the date.

## Page architecture

1. Hero header: report title (assertion, not topic), one-line subtitle,
   date + data-source note, theme toggle.
2. KPI strip: 3-5 stat tiles - big number, short label, delta vs prior
   period with an up/down indicator colored by MEANING (good/bad), not
   by direction.
3. Content sections (3-6), each: section heading as a takeaway sentence,
   short lead paragraph, then a chart / table / card grid. Alternate
   layout patterns between sections so the page has rhythm.
4. Data table section: sortable columns (click header toggles asc/desc),
   free-text filter input, and category filter chips where a dimension
   has few values.
5. Footer: methodology note, sources (real URLs if web research was
   involved), generation date.

## Design system

- Define spacing/type/color as CSS custom properties at the top.
- Palette (light): background `#FFFFFF`, panel `#F2F5FA`, text `#1F2733`,
  muted `#66707F`, primary `#1A2B4A`, accent `#2E6FDB`, warn `#E8A33D`,
  positive `#1E8E5A`, negative `#C6423F`. Derive the dark theme by
  swapping surfaces (`#10151D` background, `#1A212C` panel, `#E8EDF4`
  text), keeping the same accent hues.
- Type scale: 1.25 ratio from a 16px base; page title clamps ~28-40px
  via `clamp()`. System font stack is fine.
- Cards: 12-16px radius, 1px border in a low-contrast border color,
  subtle shadow in light theme only.
- Charts (Chart.js): wrap every canvas in a fixed-height container
  (~320px) with `maintainAspectRatio: false`; colors from the palette
  via `getComputedStyle`; direct axis labels; no more than 5 series on
  one chart; re-render charts on theme toggle so their colors follow.
- Max content width ~1080px, centered; KPI strip and card grids use
  CSS grid with `auto-fit, minmax()`.

## Content quality bar

- Section headings are findings ("Repeat buyers drive 62% of revenue"),
  not labels ("Revenue analysis").
- Every number on the page must come from the provided data or cited
  web research. No invented figures.
- Keep prose tight: lead paragraphs of 2-3 sentences; let visuals carry
  detail.

## Verification (mandatory)

- If Node.js is available, syntax-check the embedded script: extract the
  `<script>` body to a temp `.js` file (strip the DOM calls into a guard
  or use `node --check`).
- `python3 -c "import html.parser"`-based or regex sanity pass: every
  `id` referenced by `getElementById` exists; `DATA` parses as JSON
  (extract and `json.loads` it).
- Open-check with a headless fetch if a browser is unavailable: at
  minimum re-read the file and confirm both theme blocks, the toggle
  handler, and all section headings are present.
Fix and rebuild until clean.

## Delivery

1. Save with a descriptive filename, e.g. `q3_briefing.html`.
2. If the task provided an upload URL for deliverables, upload with:
   `curl -sS -X PUT --upload-file <file> -H "Content-Type: text/html; charset=utf-8" "<upload_url>"`
   Retry once on failure.
3. In your final report, state the filename and list the sections with
   their one-line findings.
