# UI spec: decayed scans for higher-order linear attention

## Audience and job

A reader who knows attention and prefix scans, most likely the paper's authors or a student in the group. In under a minute they should learn the question, what the paper showed, and what our check found. In a few minutes more they should be able to open one synthetic instance, see the six error metrics for each operator variant, compare two variants, and save a case card that a script in `tools/` accepts.

## Direction

- Product: an independent check of one theorem in Higher-order Linear Attention, plus a case inspector over the 60 instances we ran.
- Character: exact, patient, a little dry.
- World: a referee's proof sheet. Off-white paper, dark ink, one plum ink for marks the referee adds. Algebra set in a slab face, numbers in a mono.
- Moments: one measured chart (scan against serial error per instance, log scale), and the case inspector table.
- Signature: two bracketings of the same three segments, `(A B) C` beside `A (B C)`, with the residual between them. It appears once, in the extension section, where associativity is the point.

## Type pairing

Headings in Superclarendon (system on macOS, falls back to Rockwell, then Georgia). Body in Avenir Next (falls back to system sans). Figures and formulas in Menlo with tabular numbers. Two weights: 400 and 600 for headings only.

## Palette with contrast

Light: paper `#f7f6f2`, raised `#ffffff`, ink `#1d1b1f`, secondary `#4f4a55`, muted `#605a66`, accent plum `#5b235c`, hairline `rgba(29,27,31,0.12)`. Chart series: paper operator in plum, single-token fix in `#7a5c1e` (ochre ink), gamma-squared operator in ink. Dark: paper `#18161a`, raised `#211f24`, ink `#ecebef`, secondary `#c4bfc9`, muted `#aaa4b0`, accent `#d9a6d9`. Every text pair is declared in `palette.json` and checked by `prt contrast` (4.5 to 1 for text, 3 to 1 for chart marks).

## Spacing

4px grid. Page edge 24 (phone 16), section gap 48, inside a group 12. Cards 20 padding, radius 12; controls radius 8, 44px minimum height.

## Layout archetype

Proof referee sheet split. First screen: left column with the question, what the paper set out to do and its method in plain terms, the decay-off reproduction of Theorems 1 and 2 with its denominator, and one action (open the case inspector); right column with one saved example, the decay-off instance with the worst error, and its case card export. The decay-on comparison and the gamma-squared operator sit only in the study section below, framed as a setup difference in our reading of the written equations (plan 5.8). Below: our study of the decayed case, the application, then disclosures for methods and limits, evidence, sources and licenses. Stacks to one column under 900px and at enlarged text.

## Signature visualisation

The chart: 20 evaluation seeds on the x axis, relative error of the Blelloch scan against the serial update on a log y axis, one row of marks per operator variant, with the protocol tolerance drawn as a line. It is drawn from data.json, so it shows the real 60 values for the selected gamma.

## Control states

Buttons and selects: rest (hairline border), hover (raised surface step), focus (2px plum outline, offset 2), pressed (scale 0.98), disabled (muted text). Selected seed in the table: plum left rule and raised surface. Loading: status line with `aria-busy`. Error: explained message with Retry.

## Motion

One user-started playback in the inspector: Step through seeds walks the 20 seeds at 600 ms each, finite, pausable, stops when the tab is hidden, and is replaced by a static view under reduced motion. Transitions only on color and background, 120 ms ease-out.

## Copy tone

Plain statements with denominators. Headings name the setting they hold (decay off, decay on at gamma 0.9). The differing result sits in the study section, framed as a difference between two written equations in our setup. No exclamation marks, no trailing periods on labels.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0): one accent used rarely, quiet chrome, one main chart, sentence-case labels.
2. The paper's own Theorem 2 layout (operator then serial form): decided that the two equations sit side by side in the extension section.
3. Printed referee reports: decided the paper-and-ink palette and the plum mark color.
4. Edward Tufte's dot strip plots: decided dots on a log axis rather than bars, since errors span 15 orders of magnitude.
