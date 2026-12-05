# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs list in references/signs.md. I looked at 3 screenshots as images, all from the third QA run: desktop-home.png, tablet-text-200.png and phone-text-250.png.

## Direction

- Product: an independent check of Theorem 2 in Higher-order Linear Attention, plus a case inspector over the 60 decayed instances we ran.
- Character: exact, patient, a little dry.
- World: a referee's proof sheet, paper and ink with one plum mark color.
- Moments: the per-instance error chart and the inspector table.
- Signature: the two bracketings `(A B) C` and `A (B C)` with the residual between them, used once.

## Signs found and fixed

- Type: table row headers were bold by browser default (weight 700), above the 400 to 600 range. Set to 500.
- Copy: the chart's y axis label read only "error". Changed to "relative error, log scale" so the axis states what it measures.
- Layout, found by QA before the screenshots: at 250% text on a phone the h1 and the inspector heading pushed the page 85px and then 2px wider than the viewport, and two selects overflowed. Headings now cap their size by viewport width and the selects fill their label.
- Layout shift: Lighthouse measured CLS 0.18 (mobile) and 0.13 (desktop) when the app appeared after loading. `main` now reserves the viewport height, and the rerun passed the CLS check.

## Signs checked and not present

No gradients, glows, blobs, emoji, badges, pill-shaped everything, uppercase tracked labels, italic emphasis, exclamation marks or looping motion. One accent (plum) for the action, the links and the paper operator series. Numbers use tabular mono figures in one format (one-decimal scientific notation). Playback starts only when the user clicks, runs through 20 seeds once, and is hidden under reduced motion.

## Left as is

- The first screen's right column has empty space below the saved example on desktop. The left column holds the question, the paper result, the reproduction and the control. Moving content into the gap would put the decayed result on the first screen, which the sensitive-finding rule rules out.
- Claim C3 appears twice: once as the control on the first screen and once under its own setting heading in the study section.
- Per-instance values in the inspector, the saved example and the chart come from data.json. That file is projected only from the validated results/extension/summary.json, and build/check_projection.py compares every row back to it. The static page text uses only claims.json values, plus the arXiv identifier and license version listed in claims-allow.txt.

## Not verified

The phone 250% screenshot is 28518px tall and reads only as a thin strip at the size I can view it. Its readability rests on the QA checks (no overflow, no squeezed columns) rather than on my eye. No screen reader session was run.

## Rework, 2026-12-02 (plan 5.8 first screen)

First screen changed to the paper's method, the decay-off reproduction (claim C4) and the case inspector entry; the saved example is now the decay-off instance with the worst error (seed 0) with its own case card export. The decay-on comparison, the word "corrected" (only inside the quoted claim C3) and the gamma-squared operator now appear only in the study section, framed as a setup difference in our reading of the written equations. Inspector and chart labels say "Gamma-squared operator".

Screenshots opened: 3 (desktop-home top crop, tablet-text-200 top crop, desktop-dark top crop; crops in private/qa-crops/s8-*).

- Sign found and fixed: in the saved example the values wrapped into three lines ("6.2 / e- / 16") and the meta line hyphenated "in-stance". Values now stay on one line in a max-content column, and the meta line no longer hyphenates.
- No other sign found on these crops. The phone 250% screenshot was not opened (screenshot budget).

QA after the rework: 40 of 40 on both runs. The QA export step now triggers the decay-off case card (#export-base); the inspector export (#export) code path is unchanged apart from labels and was not exercised by QA in this run.
