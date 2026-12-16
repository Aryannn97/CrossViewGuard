# Final report verification - December 15, 2026

## Source snapshot and scope

The repository was fetched without authentication and inspected at `3dec4c0` on
`main`, and the LaTeX paper and README were revised locally; the audit itself
made no commits or pushes. Those revisions were published afterwards, on
December 15, through
[PR #2](https://github.com/Aryannn97/CrossViewGuard/pull/2) (merge commit
`2b816d3`). No Canvas submission has been performed or verified. The original
measured scores and committed result exports remain unchanged.

The final rubric asks for report PDF, repository URL and video URL. Earlier
proposal/planning files intentionally removed from current Git do not need to
be restored to meet that final-deliverable list. Meaningful commits from both
authors and a contribution record are present.

## Evidence checks

- Recorded source-score SHA-256 matches the manifest:
  `78b9cb59edfddd4ab21ef3806a6840bca6ca9e65024aa2bbc10bea99ac990833`.
- CPU replay reproduces 364 keyframes / 10 scenes; 73 test keyframes / 2 scenes;
  B4 accepts 228/292 rows with 163 wrong actions; 64 BEV triggers, zero approvals;
  camera-BEV agreements on triggered rows: 45, of which 41 are wrong.
- Report-only tables regenerate to the same scientific values. One unmodified
  upstream test initially failed because regenerated reliability bins differ by
  at most 3.3306690738754696e-16 across floating-point environments. The local
  repair permits tiny numeric differences only in those regenerated bins while
  retaining strict committed-file SHA-256 verification and checking regenerated
  file hashes against their own sidecar. Counts and other derived files remain
  exact. All 29 unit/integration tests then passed.
- No VLM inference, changed labels, replacement scores, synthesized data or
  new favorable experiment was introduced.
- The revised IEEE LaTeX report compiled successfully to ten pages. All pages
  were visually inspected; no clipping or unresolved citations were observed.
  Both requested URLs are clickable on the first page. The abstract is 242
  whitespace-delimited words. The build has underfull-spacing/font-substitution
  warnings, not missing-reference or compilation errors.
- All 12 bibliography entries were checked against primary paper/publisher
  records. Modern model work is related work; B0-B4 are routing baselines, not
  a reproduction of specialized SOTA driving models.
- The manuscript corrects a causal wording error: only the gate, not the frozen
  camera VLM, learns from the calibration labels. A nominal row-wise p=0.76 is
  not treated as a valid scene-level significance result because observations
  repeat frames and are temporally correlated.
- Architecture and quantitative plots are vector PDFs. Genuine camera/BEV
  image panels retain raster image content with vector annotations, which is
  appropriate for photographic/renderer inputs rather than quantitative plots.

## Video

Supplied URL: https://youtu.be/6v2EIIZlPgQ . The published page loaded and was
marked Unlisted. The player showed 1:57 (117 seconds), within the 120-second
limit. Samples showed both presenters on camera; the opening sample displayed
Aryan Dandwekar's full name. This was a sampled visual review, not continuous
audio/video analysis. It does not independently certify 60 seconds of speaking
with face and full name visible, or logged-out playback permissions. Check both
before submission. The script's intended timings are not proof of the final cut.

## Second-pass audit

The extra-careful recheck fetched `main` again and found the same `3dec4c0`
snapshot. A separate calculation from the score CSV, without the report's
metric helpers, reproduced the policy counts, risks, macro-F1, mean/p95 stored
forward times, calibration diagnostics, condition accuracies and scene label
counts. The 29-test suite passed again. No original scores or labels changed.

This pass made the following corrections:

- The stronger scene's 59.5% clean accuracy is now compared with its own
  descriptive 78.4% majority-class reference, not only with the pooled 49.3%
  reference. Both test scenes are below their respective within-scene majority
  references. These references are computed from test labels, not trained or
  tuned policies. The aggregate table caption now explicitly says frames are
  pooled across scenes.
- The STOP confusion-matrix description now accounts for all predictions:
  17 SLOW/YIELD, 11 MAINTAIN, 2 ACCELERATE and 6 STOP.
- The vector figures used standard unembedded Helvetica fonts. The final PDF
  now goes through `scripts/embed_report_fonts.py`, which requires Ghostscript
  and embeds those fonts without rasterizing plots, downsampling images or
  removing the clickable URLs. All 33 font objects are embedded. This is a
  document-build change, not a new experiment.
- The README's structure and dataset-content wording now consistently identify
  the final PDF and the included selected reconstructed evidence images.

The rebuilt ten-page PDF was visually inspected page by page. All page sizes
are US Letter, text bounds remain on-page, and there are no unresolved
citations, missing references or overfull boxes. Standard underfull-spacing
warnings remain. Architecture and quantitative figures retain vector paths;
only the genuine image-input panels contain raster images. The first-page
repository and video links remain clickable. The abstract remains 242 words.
All 12 references were rechecked against primary records.

The final source archive was extracted into a fresh directory. The documented
`PYTHONPATH=src python -m unittest discover -s tests -v` command passed all 29
tests there. Its LaTeX source compiled independently and the font-embedding
step reproduced the delivered text, ten-page layout, and vector/image counts.
All local Markdown link targets resolve. The saved PDF was retrieved again:
the storage service reserialized the PDF, but all ten pages render
pixel-identically to the reviewed PDF at 108 dpi, with matching extracted text,
links and embedded fonts. Delivery and source archive use those retrieved
bytes so their PDFs are identical.

A fresh YouTube metadata check independently returned 117 seconds and Unlisted
status. Continuous on-camera speech/name visibility and logged-out playback
remain manual checks, not certified requirements.

## Publication

Two report-extras tests failed on Windows during publication, as did two tests
on unmodified `3dec4c0`: Git converted line endings on checkout, and the
generator wrote backslash paths and CRLF JSON. Commit `8dac757` fixed the
generator and `.gitattributes` without changing scores or results. A fresh
Windows clone of `main` at `2b816d3` (Python 3.12) then passed the provenance
check, CPU replay and all 29 tests. Its final report PDF has SHA-256
`6d2b70212a83176f6b3727896c09ebe541fcc4ba7700d720b9c94e3ef2a460a1`, and the
README's local links resolve. The README links the final PDF and the video; the
old review PDF remains in the repository as historical material.

## Remaining delivery actions

1. Both teammates approve the final manuscript and its claim boundaries.
2. Check the real video in a private/logged-out browser, time on-camera speech
   and visible name, and confirm <=120 seconds. Do not fabricate a compliance
   assertion if any requirement is unmet.
3. Submit the final PDF plus the repository and genuine video URLs to Canvas.
   No official Canvas submission or receipt has been verified in this audit.

## Key limitations intentionally retained

Two test scenes; weak motion-proxy labels; annotation-derived BEV; synthetic
camera corruptions; one frozen backbone; no corrected-prompt control, learned
semantic BEV, temperature scaling, or vehicle/closed-loop safety validation.
The missing original model revision, Python and driver identifiers also limit
bitwise reconstruction of fresh GPU inference. These are study limitations,
not missing fabricated results to fill in.
