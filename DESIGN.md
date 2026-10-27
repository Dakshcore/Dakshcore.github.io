# DESIGN.md

Method: awwwards skill (juliobsz/skills), Impeccable craft floor (pbakaus/impeccable), Emil Kowalski's
apple-design notes for motion feel. Written before the rebuild.

## Brief

Personal site for Daksh Chaudhary, second-year CS student at the University of Delhi, applying for equity
research, PMS and hedge fund, and VC/PE internships. Readers: analysts and recruiters who live in Excel.
Job of the page: show real valuation work (Titan, Senco Gold, two Python tools) in under a minute, and get
an email.

Why the last version failed: it was a style, not a concept. Cream paper, a high-contrast serif, a red
accent, hairlines, tracked uppercase labels above every heading, 01/02/03 numbering, an italic accent word.
That is items 1, 3, 5, 7 and 8 on the awwwards "AI tells" list.

## Three concepts

| | A. The workbook (material) | B. Price vs value (formal) | C. Daksh = "skilled" (name) |
|---|---|---|---|
| Idea | The site is his valuation workbook: sheets instead of pages, cells instead of cards, and every figure shows the formula that made it | Every section is a pair: what the market says, what the model says, and the gap between them | The page shows skill as a set of tests passed |
| Anchor | Titan was "valued from a blank workbook"; the Copilot builds reports from one Excel workbook; Excel is his first tool | His Titan and Senco work both turn on price vs intrinsic value | The meaning of the name |
| Layout | A 12-column cell grid with 24px rows; content is placed on cells and merged ranges | Split columns, left price, right value | Checklist |
| Motion verb | snap, like a cell selection; reveals fill down row by row | converge | tick |
| Signature | One selection rectangle that jumps to whatever you point at, and the formula bar shows that cell's address and formula | A gap bar that closes | none strong |
| O / F / Fe / P | 4 / 5 / 4 / 2 | 3 / 4 / 4 / 3 | 2 / 2 / 4 / 4 |

Pick A. It is the only one where the medium is the proof: a finance reader sees a working sheet and reads
it the way they read a model. Swap test: put a designer in the sentence and it breaks, because a designer
has no formulas to show. Steal from B for one row: the Summary table shows value less price as a
real formula with a negative in accounting red.

## Concept card

- Sentence: the site is Daksh's valuation workbook, and every figure shows its formula.
- Layout rule: one cell grid. 12 columns at 768px and up, 4 below. Rows are 24px. Every block starts on a
  row line and its height is a whole number of rows.
- Type voice: Archivo. Expanded (wdth 125) and heavy (800) for display, normal width for reading.
  JetBrains Mono only for cell addresses, formulas and figures.
- Palette source: a spreadsheet application in light mode, plus the modelling convention that
  inputs are blue and negatives are red in brackets.
- Signature: the selection rectangle and the formula bar.
- Screenshot frame: the name in giant expanded type across row 2, the green selection around it, and the
  formula bar reading A2 / Daksh Chaudhary.
- 404: a cell that says #REF!, because the reference points to a page that does not exist.

## Palette

| Role | Value | Use |
|---|---|---|
| ground | #ffffff | cells |
| chrome | #f3f2f1 | title bar, formula bar, headers, sheet tabs |
| ink | #1b1b1b | text |
| muted | #605e5c | secondary text, 6.4:1 on white |
| grid | #e1dfdd | gridlines |
| line | #d1d1d1 | chrome borders |
| accent | #107c41 | the selection, active tab, primary button. Used rarely. 5.4:1 on white |
| negative | #c50f1f | negatives in brackets, 5.9:1 on white |
| input | #1f4fd1 | input cells in the DCF, by modelling convention |

One theme only. A spreadsheet is light; a dark copy would be a second design to maintain.

## Type

- Display: Archivo 800, wdth 125, tracking -0.03em. The name is set at about 15% of the sheet width so
  "Chaudhary" fills the row. That is past Impeccable's 6rem display cap on purpose: it is the one
  mega moment and it imitates a cell whose text overflows across empty cells. Every other heading stays
  at or under 6rem.
- Body: Archivo 400, wdth 100, 17px on a 24px line, measure under 70ch.
- Mono: JetBrains Mono 400/500 for addresses, formulas, numbers. Tabular figures everywhere.
- Sentence case. No eyebrow labels, no section numbers, no italic accent word.
- ₹ needs the latin-ext subset in both families.

## Grid and chrome

- Top, desktop: title row (file name, Resume, Email me), formula bar (Name Box, fx, formula), column
  headers A to L. 96px, which is four rows.
- Top, mobile: formula bar and column headers A to D.
- Left: a row-number gutter. Numbering restarts at 1 on each sheet.
- Bottom: sheet tabs as the nav (Summary, Titan, Coverage, Work, About, Contact) and a status bar.
- Gridlines on every sheet. Merged ranges have a white fill that hides the gridlines inside them, as in a
  spreadsheet.
- A script snaps the height of every merged range to whole rows, so blocks never cut a row in half.

## Motion

- Signature: the selection rectangle moves to any cell on pointer, focus or tap, in 0.16s with a quick
  ease-out. When nothing is pointed at, it follows the main cell of the sheet in view. The column header
  and row numbers of the selection light up. Under reduced motion it jumps with no tween.
- Reveals fill down: a block uncovers one row at a time with a stepped ease. Not used above the fold
  (the name uses a CSS version so it runs before hydration).
- Data bars grow from the left once.
- Idle: the caret in the formula bar blinks. Under reduced motion it stays solid.
- Copy email: marching ants around the email cell and the status bar reads "Select destination and press
  ENTER or choose Paste", the message a spreadsheet shows after a copy.
- One clock: GSAP ticker drives Lenis. No scroll listeners; the sheet in view comes from
  IntersectionObserver. No CSS transforms on anything GSAP animates.

## Hover rules

Primary targets move. On every cell the selection travels to it. Button cells also move their arrow
along its direction. Utility links (disclosures) only change colour.

## Sections

| Sheet | Layout family | Contents |
|---|---|---|
| Summary | overflow cell plus a table | Name across the full row, lede and buttons in A to D, a figures table in F to L with real formulas: value less price, upside to target |
| Titan | merged title plus data-bar tables plus a scenario sheet | Title range, two paragraphs, per-share and margin tables with in-cell data bars, a live DCF with blue input cells and an accounting double rule under enterprise value |
| Coverage | index table | One header row per item (name, type, date, key figure, code), detail rows under it |
| Work | uneven merged ranges | Iron Path in A to G, NAKSH in H to L with two figure cells, Clipping as a full-width strip |
| About | prose plus a key-data table plus a toolkit row | One cell per tool |
| Contact | final composition | Big line, email cell with HYPERLINK formula and Copy, links, disclosures |

## Honest formulas

Only formulas that are true. Constants show as constants, as a spreadsheet does.

- Value less price: =J4-J5 style reference to the two cells above it, giving (2,384.70) from 2,131 and
  4,515.70 (checked: 2131 - 4515.70 = -2384.70).
- Senco upside: =ROUND(449/317.4-1,2), shown as 41% (checked: 0.4146).
- DCF: the formulas of the working model, with named inputs Growth, WACC and TG.
- Links: =HYPERLINK("url","label").

## Genericness test

Could this page belong to anyone else? Only to another finance student, and even then the figures, the
Titan workbook story and the formulas are his. No eyebrows, no 01/02/03, no cream, no serif, no italic
accent, no cards with shadows, no gradient. Mono is used for data only.
