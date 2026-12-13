# Publish checklist

Published 2026-12-12 at https://fengyee.github.io/two-level-terrain-inr/
(repository `Fengyee/two-level-terrain-inr`, Pages from `main`). Sections 2 to 4
are done; the live page and every asset were checked. What remains is section 1:
the arXiv button and BibTeX fields once the id is announced, then the venue and
DOI once the paper is accepted.

## 1. Links to fill in

No arXiv, DOI or Code button is on the page, because none would have a target.
Each is added at the marker
`<!-- PUBLISH: arXiv / DOI / Code buttons go here; see PUBLISH-CHECKLIST.md -->`
in the hero of `index.html` (above the one-sentence summary).

### arXiv (once the id exists)

1. `index.html`, at the marker, insert (replace `XXXX.XXXXX`):

   ```html
   <div class="publication-links">
     <span class="link-block">
       <a href="https://arxiv.org/abs/XXXX.XXXXX" target="_blank" class="external-link button is-normal is-rounded is-dark">
         <span>arXiv</span>
       </a>
     </span>
   </div>
   ```

2. `index.html`, BibTeX block, and `README.md`, Citation block: add
   `eprint = {XXXX.XXXXX}`, `archivePrefix = {arXiv}` and
   `primaryClass = {...}` (the primary class chosen at upload).
3. `README.md`: add `· [**Paper (arXiv)**](https://arxiv.org/abs/XXXX.XXXXX)`
   after the project-page link.
4. Compare the abstract shown on arXiv with the Abstract block of the page. The
   page quotes `paper/sec/abstract.tex` as of 2026-12-12 verbatim; if the
   submitted abstract changed, update the page.

### DOI and venue (once the paper is accepted)

1. `index.html`, hero status line ("Under review at ACM Transactions on Spatial
   Algorithms and Systems (TSAS)"): replace with the venue and year.
2. `index.html`, the two `content="Under review at ACM TSAS. ..."` meta tags
   (`description` and `og:description`): replace the first sentence.
3. `README.md`: replace the "Under review at ..." line.
4. BibTeX in `index.html` and `README.md`: change `@misc` to `@article`, add
   `journal = {ACM Transactions on Spatial Algorithms and Systems}`, set `year`,
   and add `volume`, `number`, `doi`. Until acceptance the entry names no venue:
   a citation must not point to a journal that has not accepted the paper.
5. Add a second `link-block` button at the marker pointing to
   `https://doi.org/<DOI>`.
6. The page hosts no PDF of the paper; keep it that way and link arXiv and the
   DOI.

### Code (once a release exists)

1. Add a `link-block` button labelled "Code" at the marker, pointing to the
   released repository. Do not add it before the target has code in it.
2. `README.md`: add a "Code" section and a license entry for the code.

## 2. Before the first push

- Re-read the page against the final manuscript. Every number on the page was
  taken from `paper/sec/experiments.tex` as of 2026-12-12; if the paper's
  results or figure data changed since, update the page and rerun
  `tools/render_assets.py` (README, "Rebuilding the images").
- `git log --stat` and decide whether the history is what should be public;
  rewriting it is free before the first push.

## 3. Publish

1. Create the public repository `Fengyee/two-level-terrain-inr` (the page's
   `og:url` and `og:image` assume `https://fengyee.github.io/two-level-terrain-inr/`).

   ```bash
   gh repo create Fengyee/two-level-terrain-inr --public --source . --remote origin --push
   ```

2. Enable GitHub Pages: Settings → Pages → Source "Deploy from a branch",
   branch `main`, folder `/ (root)`. `.nojekyll` is already in the repository.
3. Wait for the Pages build, then open
   https://fengyee.github.io/two-level-terrain-inr/.

## 4. Browser checks after publishing

- The page renders, and every image, both curve SVGs and both GLB models load
  (no 404 in the network panel).
- Both comparison sliders drag (top of the page and the seams section), and
  the two buttons of the 3D view switch the model. The 3D viewer script comes
  from `ajax.googleapis.com`; check that it loaded.
- At a phone width (about 375 px): the title wraps, the three-image strip
  stacks, the narrow curve is served, and nothing overflows sideways.
- With the system in dark mode: the page stays light (the template has no dark
  theme).
- The link to the earlier work in the hero opens
  https://fengyee.github.io/huvr_siren/.
- `https://fengyee.github.io/two-level-terrain-inr/static/images/og_banner.jpg`
  returns 200, and a link preview (e.g. pasted into Slack) shows the title,
  description and banner.
- Add a link to this page from the earlier project page if wanted.
