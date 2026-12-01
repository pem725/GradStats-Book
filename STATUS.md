# Book Build Dashboard — *Statistics by Us for You*

Living tracker for the book: what is built, what runs, and what is still open.
Codex and Claude update this file as verification changes.

_Last updated: 2026-09-23_

---

## 1. Infrastructure & Publishing

| Item | Status | Notes |
|------|:------:|-------|
| GitHub Pages publishing | ✅ live | `.github/workflows/publish.yml` renders on push to `main` → `gh-pages`. Site: <https://pem725.github.io/GradStats-Book/> |
| `_book/` out of version control | ✅ done | `/_book/` and `/docs/` gitignored. A concurrent 2026-09-23 commit captured temporary root-level render artifacts; those tracked files need a separate cleanup. |
| Render time in CI | ~35–45 min | Four interpreters now run during the render, so it is no longer a two-minute job. |
| Bibliography | ✅ wired | Six files in `_quarto.yml`: `statbook.bib`, `packages.bib` (auto-generated), `Methods.bib`, `PSYC643.bib`, `Rasch.bib`, `mcknight-pubs.bib`. |
| CLAUDE.md | ✅ current | Guidance for future sessions; kept in step with the build. |

**Publishing model:** edit `.qmd` files and `git push`. The Action renders the whole
book — running every R, SPSS, Julia and Python chunk — and deploys. No local
render-and-commit needed.

**Two machines.** PEM also develops from Positron elsewhere and pushes to `main`
independently, so `main` can diverge. Always `git fetch` and merge before pushing.

---

## 2. The Four-Language Build

Executable tabs run during render. Eight language tabs are deliberately static.
This is the newest and most fragile part of the machinery, so it gets its own section.

`_engines.R` (sourced by `_common.R`) defines knitr engines for `pspp`, `julia` and
`python`. Each writes the chunk to a scratch file, runs the real interpreter, captures
stdout, and collects any figure the chunk drew.

| | count |
|---|---:|
| tabsets | 109 |
| live `{r}` chunks | 191 |
| live `{pspp}` chunks | 100 |
| live `{julia}` chunks | 108 |
| live `{python}` chunks | 108 |
| deliberately static language tabs | 11 (9 SPSS, 1 Julia, 1 Python) |

The interactive helix in `intro.qmd` has deliberately static Julia and Python tabs.
Three SPSS tabs are reserved for Jeff below; three more are static where PSPP lacks
the chart command. Three IBM SPSS 27+ power-analysis tabs are static because PSPP
does not implement `POWER`. Run `python3 review/inventory.py` to reproduce these counts.

**A green render is not yet a clean four-language verification.** The local full
render on 2026-09-23 exited successfully, but generated HTML still contains raw PSPP
errors in ten executable SPSS blocks across chapters 15, 20, 21, and 30. The PSPP
engine in `_engines.R` does not currently reject failed runs. See `HANDOFF.md` and
`handoffs/2026-09-23-codex-review.md`.

**Nothing is shared between chunks except through files.** Every non-R tab therefore
loads its own data — shared loaders in `setup/load_data.{R,sps,jl,py}`, per-dataset ones
like `data/knox.sps` and `data/mod3data.sps`.

**Graceful degradation.** A missing interpreter falls back to static text and logs
`BOOK-STATIC [engine] chapter label: why`. The build never goes red on a machine without
the toolchains, and grepping a render log says exactly which tabs showed less than they
promised. The workflow's "Verify the toolchains" step runs `_engines.R`'s own probes
*before* the render and fails the job if Julia or Python is unusable.

### Hard-won lessons (each cost a build)

- **`LD_LIBRARY_PATH`** — R exports it pointing at its own lib directory and children
  inherit it, so Python's compiled extensions resolved against R's BLAS/LAPACK and
  `import pandas` died. Worked from a shell, failed from R. `.book_run()` clears and
  restores it.
- **PSPP's `/DELIMITERS`** — it reads escapes literally, so `' \t'` is a backslash and a
  letter, not a tab. The Knox file mixes spaces and tabs, so values slid silently into
  the wrong variables. No error, no warning, just wrong numbers.
- **Julia on the runner** — Ubuntu ships a Julia binary, so the engine found it, the
  packages were absent, and the published book printed `Segmentation fault (core
  dumped)` as though it were a result. Pinned to 1.11.5 with the committed
  `Manifest.toml` instantiated.
- **PSPP is a subset of SPSS** — no `UNIANOVA /CONTRAST` (spell codes out with `COMPUTE`
  + `REGRESSION`), no `FACTOR /EXTRACTION=ML` (use PAF, note the one-word change),
  `GLM` not `UNIANOVA`. Factor signs are arbitrary and PSPP sometimes flips one.

### The three reliability tabs that stay static

These three are the `RELIABILITY /MODEL=ALPHA` SPSS tabs in `10-reliability.qmd` (lines
332, 404, 481) — the section **reserved for Jeff Stuewig to write**. PSPP 2.0 does
implement `RELIABILITY`, so they could be made to run; they are held deliberately, not
for want of a toolchain. Their tabsets show output under R, Julia and Python and none
under SPSS until Jeff's section lands.

Where a language genuinely cannot do a procedure, its tab says so and names the tool
that can. IBM SPSS Statistics 27+ Base Edition has `POWER MEANS INDEPENDENT`;
chapter 9 now shows its documented syntax, pending an IBM SPSS run. Base SPSS has no latent class
analysis (Latent GOLD, Mplus, `poLCA`), and no Rasch calibration (Winsteps, ConQuest,
`eRm`/`TAM`). That is the house include/exclude rule: name the gap, never manufacture
syntax that would not run.

---

## 3. Book Structure

Twelve parts, thirty-two numbered chapters, plus front and back matter. Order lives in
`_quarto.yml`, not in filename order.

| Part | Chapters |
|------|----------|
| _(front)_ | `index` · `foreword` · `preface` · `author` · `intro` |
| The Basics | 02 Distributions · 03 Central Tendency · 04 Dispersion · 05 Data Cleaning |
| Making Inferences with Data | 06 z-Distribution · 07 Covariance · 08 Hypothesis Testing · 09 Power |
| Checking Our Data | 10 Reliability · 11 Validity · 18 Rasch |
| Preparing Our Data | 31 Data Reduction |
| Using Models | 12 GLM & Covariance · 13 Point-Biserial · 14 Bivariate Regression · 15 MRC · 16 ANOVA & GLM · 17 Basic ANOVA · 19 Coding Categorical Predictors |
| Latent Variable Models | 28 CFA/SEM · 32 Measurement Invariance · 29 Latent Class · 30 IRT & Generalizability |
| Causal Inference | 33 DAGs and the back door |
| Beyond the Normal Curve | 20 Resampling, robust methods, Bayes |
| Displaying Data | 21 Graphics · 22 Tables |
| Statistics in the Wild | 23 The Sports Page · 24 Depression Profiles · 25 Building a Measure · 26 Missing Data |
| The Methods in Practice | 27 Showcase |
| Appendices | `three-languages` · `setup` · `required-packages` · `changelog` |
| _(back)_ | `references` |

**All chapters are drafted and the render exits successfully, with PSPP errors still
published as noted above.** No stubs and no `foo`/`bar`/`baz`
placeholders remain. The one deliberate blank is `foreword.qmd`, held for an outside
colleague to write in their own words.

The largest chapters are `19-coding` (747 lines, 9 tabsets), `20-beyond` (708 / 10),
`10-reliability` (510 / 7), `15-MRC` (508 / 6), `21-graphics` (467 / 7), and
`18-rasch` (423 / 4).

**Ch. 18 — Rasch, honoring Ben Wright.** From-scratch JMLE (the BIGSTEPS/UCON engine)
running on Wright's *actual* Knox Cube Test data (`data/knox.dat`, 35 named children ×
18 tapping items from *Best Test Design*). Converges in 31 iterations, sets aside the 3
all-pass and 1 no-pass items automatically, and recovers Wright's difficulty ladder
(Spearman 0.97 against item order). All four languages read the same file and agree.
The source PDFs are gitignored — large and copyrighted, never committed.

---

## 4. Source Material (Google Drive → `Teaching/`)

| Drive location | Folder ID | Feeds |
|----------------|-----------|-------|
| `Teaching/R/` (Regression1–9.R, Basics.R, datasets) | `0B1KESQbSMul1VWt2OTluc2NvRlk` | 14–17, 19 |
| `Teaching/PSYC/611` (Adv Stat Research Methods) | `0B1KESQbSMul1amdwRE9XclBzQXM` | 06–09 |
| `Teaching/PSYC/642` (GLM I) | `1lnNNP_2E-EBTvctziFyk1EKqjxqdPx4i` | 12–16 |
| `Teaching/PSYC/643` (GLM II) | `1kcGbfbX5oLRml-YqvszKpAnNXbZnm845` | 14–16 |
| `Teaching/PSYC/644` (GLM III) | `0B1KESQbSMul1TnhrS0VUaWtSYmc` | 15–16 |
| `Teaching/PSYC/612` (Regression / mediation) | `0B1KESQbSMul1M0ZsamVMSEVObFk` | 14–15 |
| `Teaching/PSYC/757 & 892` (Bayesian) | `1qN6IiOJS-BwP3YFBsnYK6NGsE02mvh8H` | 20 |
| `Teaching/Rasch/` (measurement) | `0B1KESQbSMul1bDhHcG9qdHpvNm8` | 10, 11, 18, 30 |
| Local Zotero PDF library (5,082 PDFs) | `~/Zotero/storage/` | references |

Giant research libraries (`CRC.bib` 4.9 MB, `delphi.bib` 3.8 MB) are deliberately
**excluded** from the repo.

---

## 5. Open Items

- [ ] **Ch. 10 `RELIABILITY /MODEL=ALPHA`** — reserved for Jeff Stuewig to write.
- [ ] **`foreword.qmd`** — awaiting the invited colleague.
- [ ] **Voice/structure review** of the drafted chapters (PEM).
- [x] ~~**Remove the ten raw PSPP error blocks**~~ — by 2026-12-01 only two remained on the live site, both `REGRESSION` warnings: ch12 `group` and ch17 `dose` were strings, so PSPP dropped them and ran a regression with no predictor. Now spelled out as 0/1 codes with `COMPUTE`; F matches R (14.65, 8.06). *Making the engine fail loudly on PSPP errors is still open.*
- [ ] **Review code and statistical claims** using the evidence ledger in `handoffs/`.

All seven tabsets in `10-reliability.qmd` now agree to the printed two decimals across
R, Julia and Python. Verified from the rendered HTML, not from the source.

### Known quirks, deliberately left alone

- **`.gitignore` patterns are literal, not stems.** The rule `pspp.png` does not match
  `pspp.png-2`, so `pspp.png-2` … `-7` and `pspp.svg` are tracked in the repo even
  though the same commit that added the rule meant to exclude them. Widening it to
  `pspp.png*` would catch future spill, but gitignore never retroactively untracks a
  file, so the existing seven would still need `git rm --cached`. Kept as is, on purpose.
- `_poc_engines.*` is the proof-of-concept that became `_engines.R`. Nothing in the book
  references it; it is kept as a record of the scratch work.
- `statbook.bib.bak` is a 70-line backup from the initial commit; the live file is 79
  lines. Kept.
- `Module{1,2}demostration.qmd` are standalone demos rendered outside the book. The
  `.qmd` sources are tracked on purpose; their `.html` and `_files/` output is ignored.

### Corrections made along the way

- MRC coefficient t-test df: `n-1` → **`n-k-1`**.
- Omnibus F comment replaced with `F = (R²/k)/((1-R²)/(n-k-1))`.
- Separated *semipartial* vs *partial* correlation vs *standardized coefficient*.
- Power: **stricter α lowers power** — the 611 slides had it backwards.
- Knox Cube SPSS loader read a literal `\t` and silently mis-parsed every item.
- **The depression chapter's SPSS block returned 0, not 1,653,955,415.** A continuation
  line beginning with `*` is a comment in SPSS syntax, so the two `* (EXP(...))` lines of
  the inclusion-exclusion sum were silently dropped and the loop summed $(-1)^i$ to zero.
  Operators now end their lines. One occurrence book-wide; the trap is written up in the
  [four-language appendix](three-languages.qmd).
- **The reliability chapter's Python Cohen's *d* had the wrong sign.** `sorted(pd.unique())`
  ordered the groups F, M while R's `as_factor()` orders by appearance, M, F — so Python
  would have printed +2.62 against R's −2.62 the moment the tab went live.
- **McDonald's omega disagreed in the second decimal**, R 0.82 against Julia and Python
  0.81. Not a methods gap: R's `factanal` factors the *correlation* matrix while
  `MultivariateStats` and `sklearn` were handed raw covariances, and the two exact values
  (0.8153 and 0.8140) happened to straddle the 0.815 rounding boundary. Standardising
  first brings both to 0.81531 against R's 0.815309 — agreement to five decimals.
- **Four Julia and Python tabs printed sixteen digits** where the house rule is two, and
  one Julia tab echoed a stray five-element vector because `lam = ...; psi = var(fa)`
  takes the value of its last statement. Both fixed; `psi` now gets its own line.
- **SPSS readers could not load any data** (reported by Jeff). Three faults, all
  confirmed by running it from outside the book folder:
  1. Every path is relative to the book folder, and SPSS on Windows never starts there.
     `setup/load_data.sps` now carries a commented `CD` line as the single edit point,
     followed by `SHOW DIRECTORY.` so a wrong path is visible immediately instead of
     surfacing later as "Can't find data/sim/….sps in include file search path".
  2. **The documented workaround did not work.** `setup.qmd` said to "edit the one path
     inside `load_data.sps`", but there are two layers: the macro inserts a loader from
     `data/sim/`, and that loader reads its `.csv` with a relative path of its own.
     Only fixing the working directory fixes both.
  3. The page linked the single loader file, which does nothing without the 99 files
     under `data/`, and the only alternative on offer was cloning a git repository.
     Jeff does not use GitHub, and neither will most readers. The book now **publishes
     its own data bundle**: `setup/make_data_zip.R` runs as a `post-render` hook and
     builds `_book/gradstats-data.zip` (about 700 KB — `data/`, all four loaders, and a
     plain-language `README.txt`), so the setup page hands out one ordinary link,
     <https://pem725.github.io/GradStats-Book/gradstats-data.zip>, on the same site the
     reader is already on. Built every render, never committed, so it cannot drift.
     Needs the `zip` binary; the workflow now installs it, and a missing one logs
     `BOOK-NOZIP` rather than failing the build.
- **`setup.qmd` lost its Julia and Python rows.** A `::: {.callout-note}` sat in the
  middle of the loader table, and a markdown table cannot be interrupted by a div, so
  both rows rendered as raw pipe-delimited text glued onto the end of a sentence inside
  the callout. The callout now follows the complete table. One occurrence book-wide.
- Seven contrast-coding schemes in Ch. 19 rewritten to run in PSPP; all reproduce the R
  coefficients exactly, and the regression sums of squares come out identical across all
  five pet schemes — which is the chapter's whole argument.
