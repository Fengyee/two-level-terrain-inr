# Amortized Two-Level Implicit Neural Representations for Terrain Storage and Analysis

**Haoan Feng, Xin Xu, Leila De Floriani**, University of Maryland, College Park

Under review at ACM Transactions on Spatial Algorithms and Systems (TSAS).

[**Project page**](https://fengyee.github.io/two-level-terrain-inr/) · [**Paper (arXiv)**](https://arxiv.org/abs/2612.20351)

The MIT license of this repository covers the site code only; the figures
have their own terms, see [License](#license).

![Shaded relief of a 30-tile area: on the left the shape fields decoded from the first part of each file, on the right the full reconstruction decoded from the whole files.](static/images/og_banner.jpg)

One forward pass turns a terrain tile into a file of a few kilobytes. Its first
part alone decodes into a smooth surface for analysis, and the whole file into
the full reconstruction.

This work extends our earlier study,
[Rethinking Amortized Neural Representations for High-Resolution Terrain Elevation Data](https://fengyee.github.io/huvr_siren/)
(ACM SIGSPATIAL 2026).

## Citation

```bibtex
@misc{feng2026twolevel,
  title  = {Amortized Two-Level Implicit Neural Representations for Terrain Storage and Analysis},
  author = {Feng, Haoan and Xu, Xin and De Floriani, Leila},
  year   = {2026},
  eprint = {2612.20351},
  archivePrefix = {arXiv},
  primaryClass = {cs.CV},
  url = {https://arxiv.org/abs/2612.20351}
}
```

## License

The MIT license in `LICENSE` covers the site code only. Other terms apply to
the rest of this repository:

- **Site code** (`index.html`, `static/css/index.css`, `static/js/index.js`, `tools/`): MIT, see `LICENSE`.
- **Page template**: adapted from the
  [Nerfies project page](https://github.com/nerfies/nerfies.github.io),
  released under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- **Images and 3D models** (`static/images/*`, `static/models/*`): not covered
  by the MIT license. They are © 2026 the authors and show elevation data of
  third parties under these terms: National Land Survey of Finland Elevation
  model 2 m 11/2026 (CC BY 4.0; `teaser_*`, `og_banner.jpg`, `seams_*`,
  `analysis_0_*`), USGS 3DEP, courtesy of the U.S. Geological Survey (`how_*`,
  `method_diagram.png`, `tile_*.glb`), and FABDEM v1.2, University of Bristol
  (`analysis_1_*`), which are offered under
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

## Rebuilding the images

`tools/render_assets.py` draws every image and 3D model of the page from the
arrays and tables of the paper repository (see its docstring):

```bash
uv run --with numpy --with scipy --with matplotlib --with pillow --with pandas --with trimesh \
    python tools/render_assets.py --paper-repo /path/to/inr_hypernetwork
```
