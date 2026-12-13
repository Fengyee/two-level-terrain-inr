"""Render the page-native visuals of the project page from the paper's own arrays.

    uv run --with numpy --with scipy --with matplotlib --with pillow --with pandas --with trimesh \
        python tools/render_assets.py --paper-repo /path/to/inr_hypernetwork

Reads (read-only) from the paper repository:
  experiments/final-report/data/paper-figures/{area,overview-tile,coarse-analysis}.npz
  experiments/final-report/data/main-comparison/curves-zfp/test-curves.csv
  paper/figures/overview.png
and writes static/images/* and static/models/*.

The rendering follows the paper's plotting code (paper/figures/src/style.py and
make_qualitative.py): gist_earth elevation tint with a hillshade lit from azimuth 315,
altitude 45, viridis for slope, and the paper's colour per method. The hillshade is
drawn stronger than in print, because a screen image is looked at, not read. Every
visual shows the data and the comparisons of the paper's figures; nothing is recomputed.
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import colormaps  # noqa: E402
from matplotlib.colors import LightSource, Normalize  # noqa: E402
from PIL import Image  # noqa: E402
from scipy.ndimage import zoom  # noqa: E402

SITE = Path(__file__).resolve().parents[1]
IMAGES = SITE / "static" / "images"
MODELS = SITE / "static" / "models"
ELEV = colormaps["gist_earth"]
SLOPE = colormaps["viridis"]
JPEG = dict(quality=93, subsampling=0, optimize=True)

# paper/figures/src/style.py, METHODS
METHODS = {
    "our method": ("Ours", "#000000"),
    "conference_method": ("HUVR, HUVR+SIREN", "#0072B2"),   # the two curves nearly coincide: one label
    "HUVR": ("", "#56B4E9"),
    "sz3": ("SZ3", "#D55E00"),
}
# paper/figures/src/make_qualitative.py, CP_STYLE: 0 peak, 1 pit, 2 saddle
CP_STYLE = {0: ("^", "#D55E00"), 1: ("v", "#0072B2"), 2: ("X", "#000000")}


def hillshaded(z: np.ndarray, vmin: float, vmax: float, spacing: float, exaggeration: float = 1.0,
               strength: float = 0.9) -> np.ndarray:
    """Elevation tint times a hillshade, as in the paper's rasters but with a stronger shade."""
    rgb = ELEV(Normalize(vmin, vmax)(z))[..., :3]
    shade = LightSource(azdeg=315, altdeg=45).hillshade(z, vert_exag=exaggeration, dx=spacing, dy=spacing)
    # a flat surface lit from 45 degrees has shade sin(45 deg); it keeps its tint, slopes darken or brighten
    return np.clip(rgb * (1 + strength * (shade[..., None] - np.sin(np.pi / 4))), 0, 1)


def upsample(z: np.ndarray, factor: float) -> np.ndarray:
    """Bicubic resampling of an elevation array, for display above its native size."""
    return zoom(z.astype(np.float64), factor, order=3, mode="nearest", grid_mode=True)


def save_rgb(rgb: np.ndarray, path: Path) -> None:
    image = Image.fromarray((rgb * 255).round().astype(np.uint8))
    image.save(path, **(JPEG if path.suffix == ".jpg" else {}))
    print(f"{path.relative_to(SITE)}  {image.size[0]}x{image.size[1]}  {path.stat().st_size / 1000:.0f} KB")


# ------------------------------------------------------------------ area: teaser and seams

TEASER_ROWS = slice(608, 1408)       # 800 of the 1536 rows: 1280 x 800 samples, 2.56 x 1.6 km
SEAM_ROWS, SEAM_COLS = slice(640, 1152), slice(0, 1280)    # 1280 x 512 samples across two rows of tile boundaries


def area(arrays: Path) -> None:
    d = np.load(arrays / "area.npz")
    gsd = float(d["gsd_m"])
    ref = d["reference"]
    vmin, vmax = float(ref[d["valid"]].min()), float(ref[d["valid"]].max())

    def render(key: str, rows: slice, cols: slice, factor: float) -> np.ndarray:
        z = upsample(d[key][rows, cols], factor)
        return hillshaded(z, vmin, vmax, gsd / factor, exaggeration=2.0)

    everything = slice(None)
    full = render("full_reconstruction", TEASER_ROWS, everything, 1.5)
    shape = render("coarse_field_joint", TEASER_ROWS, everything, 1.5)
    save_rgb(full, IMAGES / "teaser_full.jpg")
    save_rgb(shape, IMAGES / "teaser_shape.jpg")

    # social card: the teaser, shape fields on the left of a divider and full reconstruction on the right
    h, w = full.shape[:2]
    card = full.copy()
    card[:, : w // 2] = shape[:, : w // 2]
    card[:, w // 2 - 2: w // 2 + 2] = 1.0
    top = (h - round(w * 630 / 1200)) // 2
    card = Image.fromarray((card[top: top + round(w * 630 / 1200)] * 255).round().astype(np.uint8))
    card.resize((1200, 630), Image.LANCZOS).save(IMAGES / "og_banner.jpg", **JPEG)

    # seams: slope magnitude of the two shape fields by finite differences on one scale, as in the paper's
    # large-area figure (viridis, upper limit at the 99th percentile of the jointly decoded field)
    def slope(key: str) -> np.ndarray:
        gy, gx = np.gradient(d[key].astype(np.float64), gsd)
        return np.hypot(gx, gy)

    joint, independent = slope("coarse_field_joint"), slope("coarse_field_independent")
    s_max = float(np.percentile(joint, 99))
    for field, name in ((independent, "independent"), (joint, "joint")):
        shown = np.clip(upsample(field[SEAM_ROWS, SEAM_COLS], 1.5), 0, None)
        save_rgb(SLOPE(Normalize(0, s_max)(shown))[..., :3], IMAGES / f"seams_{name}.jpg")
    print("area credit:", str(d["credit"]))


# ------------------------------------------------------------------ overview tile: strip and 3D models

def overview(arrays: Path) -> None:
    d = np.load(arrays / "overview-tile.npz")
    gsd = float(d["gsd_m"])
    ref = d["reference"]
    vmin, vmax = float(ref.min()), float(ref.max())
    for key, name in (("reference", "tile"), ("coarse_field", "shape"), ("full_reconstruction", "full")):
        save_rgb(hillshaded(upsample(d[key], 3.0), vmin, vmax, gsd / 3.0), IMAGES / f"how_{name}.jpg")
    parts = {k: int(d[f"bytes_{k}"]) for k in ("header", "region_stream", "patch_stream", "total")}
    print("overview file parts (bytes):", parts)

    import trimesh
    MODELS.mkdir(parents=True, exist_ok=True)
    n = 192                                   # the 256 x 256 tile resampled to 192 x 192, to keep the models small
    rows, cols = np.mgrid[0:n, 0:n]
    index = rows * n + cols
    a, b, c, e = index[:-1, :-1].ravel(), index[:-1, 1:].ravel(), index[1:, :-1].ravel(), index[1:, 1:].ravel()
    faces = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, e], 1)])
    # a gray skirt down to a flat base turns the surface into a solid block; it has its own vertices
    edge = np.concatenate([index[0, :], index[1:, -1], index[-1, -2::-1], index[-2:0:-1, 0]])
    k = np.arange(len(edge))
    rim, low = n * n + k, n * n + len(edge) + k
    walls = np.concatenate([np.stack([rim, np.roll(rim, -1), low], 1), np.stack([np.roll(rim, -1), np.roll(low, -1), low], 1)])
    relief = (vmax - vmin) / ((ref.shape[0] - 1) * gsd)   # elevation range over the tile's side: no exaggeration
    for key, name in (("coarse_field", "shape"), ("full_reconstruction", "full")):
        z = upsample(d[key], n / ref.shape[0])
        height = (z.ravel() - vmin) / (vmax - vmin) * relief
        # x east, y up, z south; one unit is the tile's side
        top = np.stack([cols.ravel() / (n - 1) - 0.5, height, rows.ravel() / (n - 1) - 0.5], 1)
        base = top[edge].copy()
        base[:, 1] = -0.04
        # glTF vertex colours are linear: convert the sRGB tint
        tint = ELEV(Normalize(vmin, vmax)(z.ravel()))[:, :3] ** 2.2
        colors = np.concatenate([tint, np.full((2 * len(edge), 3), 0.25)])
        colors = np.concatenate([colors, np.ones((len(colors), 1))], 1)
        mesh = trimesh.Trimesh(vertices=np.concatenate([top, top[edge], base]), faces=np.concatenate([faces, walls]),
                               vertex_colors=(colors * 255).round().astype(np.uint8), process=False)
        mesh.vertex_normals  # computed and exported, so the viewer shades smoothly
        path = MODELS / f"tile_{name}.glb"
        path.write_bytes(trimesh.exchange.gltf.export_glb(mesh, include_normals=True))
        print(f"{path.relative_to(SITE)}  {len(mesh.vertices)} vertices  {path.stat().st_size / 1e6:.1f} MB")


# ------------------------------------------------------------------ analysis on the shape field

def analysis(arrays: Path) -> None:
    d = np.load(arrays / "coarse-analysis.npz")
    for i in range(d["reference"].shape[0]):
        gsd = float(d["gsd_m"][i])
        ref, field = d["reference"][i], d["coarse_field"][i]
        vmin, vmax = float(ref.min()), float(ref.max())
        save_rgb(hillshaded(upsample(ref, 3.0), vmin, vmax, gsd / 3.0), IMAGES / f"analysis_{i}_tile.jpg")

        slope_field = np.hypot(*d["coarse_gradient"][i])
        slope_target = np.hypot(*d["target_gradient"][i])
        s_max = float(np.nanpercentile(np.concatenate([slope_target[np.isfinite(slope_target)],
                                                       slope_field.ravel()]), 99.5))
        save_rgb(SLOPE(Normalize(0, s_max)(upsample(slope_field, 3.0)))[..., :3],
                 IMAGES / f"analysis_{i}_slope.jpg")

        # shape field with the critical points of the smoothed tile (open) and its own (filled)
        fig = plt.figure(figsize=(7.68, 7.68), dpi=100)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(hillshaded(upsample(field, 3.0), vmin, vmax, gsd / 3.0), extent=(-0.5, 255.5, 255.5, -0.5),
                  interpolation="nearest")
        for which, filled in (("target", False), ("field", True)):
            points = d[f"critical_points_{which}_{i}"]
            for kind, (marker, color) in CP_STYLE.items():
                sel = points[points[:, 2] == kind]
                if not len(sel):
                    continue
                if filled:
                    ax.scatter(sel[:, 1], sel[:, 0], marker=marker, s=520, c=color, edgecolors="white",
                               linewidths=2.0, zorder=4)
                else:
                    ax.scatter(sel[:, 1], sel[:, 0], marker=marker, s=2300, facecolors="none", edgecolors="white",
                               linewidths=9.5, zorder=2)
                    ax.scatter(sel[:, 1], sel[:, 0], marker=marker, s=2300, facecolors="none", edgecolors=color,
                               linewidths=5.0, zorder=3)
        ax.set_xlim(-0.5, 255.5)
        ax.set_ylim(255.5, -0.5)
        ax.axis("off")
        path = IMAGES / f"analysis_{i}_shape.jpg"
        fig.savefig(path, pil_kwargs=JPEG)
        plt.close(fig)
        print(f"{path.relative_to(SITE)}  source {d['sources'][i]}  "
              f"points target/field {len(d[f'critical_points_target_{i}'])}/{len(d[f'critical_points_field_{i}'])}")


# ------------------------------------------------------------------ file size-error curve

def curve(data: Path) -> None:
    """The paper's group-averaged file size-error curves (its figure of that name, enlarged view), redrawn with
    screen-sized type. Same file, same rows: main-comparison/curves-zfp/test-curves.csv, the group-averaged group,
    the mean over seeds for our method."""
    d = pd.read_csv(data / "main-comparison/curves-zfp/test-curves.csv")
    d = d[d.group == "T1+T2+T3+T4+T5"]
    d = d[(d.method != "our method") | (d.seed == "mean")]
    ours = d[d.method == "our method"]
    lo, hi = ours.bytes.min() / 1000, ours.bytes.max() / 1000
    print(f"curve: our range {lo:.2f}-{hi:.2f} KB, {ours.psnr.min():.1f}-{ours.psnr.max():.1f} dB")
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial"],
                         "svg.fonttype": "none", "axes.spines.top": False, "axes.spines.right": False})
    # label positions (KB, dB, horizontal alignment), placed beside each curve
    labels = {"our method": (3.55, 49.6, "right"), "sz3": (2.35, 40.4, "left"),
              "HUVR": (2.62, 36.4, "left"), "conference_method": (4.55, 43.2, "left")}
    for name, size, font in (("size_error", (7.6, 4.6), 15), ("size_error_narrow", (4.4, 4.4), 15)):
        fig, ax = plt.subplots(figsize=size)
        ax.axvspan(lo, hi, color="0.93", lw=0, zorder=0)
        for method, (label, color) in METHODS.items():
            c = d[d.method == method].sort_values("bytes")
            is_ours = method == "our method"
            ax.plot(c.bytes / 1000, c.psnr, color=color, lw=3.2 if is_ours else 2.0, zorder=10 if is_ours else 5,
                    marker="o" if is_ours else None, ms=5, solid_capstyle="round")
            x, y, align = labels[method]
            if name == "size_error_narrow" and method == "conference_method":
                x, y = 4.3, 41.6
            ax.text(x, y, label, color=color, fontsize=font, fontweight="bold" if is_ours else "normal", ha=align,
                    va="center", zorder=12)
        ax.set_xscale("log")
        ax.set_xlim(2.0, 10.5)
        ax.set_ylim(35, 52)
        ax.set_xticks([2, 3, 4, 5, 7, 10])
        ax.set_xticklabels(["2", "3", "4", "5", "7", "10"])
        ax.minorticks_off()
        ax.set_yticks([36, 40, 44, 48, 52])
        ax.tick_params(labelsize=font - 1, length=4, width=0.8, colors="#333")
        ax.set_xlabel("File size per tile (KB)", fontsize=font, color="#333")
        ax.set_ylabel("PSNR (dB)", fontsize=font, color="#333")
        ax.grid(axis="y", lw=0.6, color="0.85")
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#555")
        fig.tight_layout(pad=0.4)
        path = IMAGES / f"{name}.svg"
        fig.savefig(path, metadata={"Date": None})
        plt.close(fig)
        print(f"{path.relative_to(SITE)}  {path.stat().st_size / 1000:.0f} KB")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--paper-repo", type=Path, required=True, help="checkout of the paper repository")
    parser.add_argument("--only", nargs="*", choices=["area", "overview", "analysis", "curve", "diagram"])
    args = parser.parse_args()
    data = args.paper_repo / "experiments/final-report/data"
    arrays = data / "paper-figures"
    IMAGES.mkdir(parents=True, exist_ok=True)
    steps = {"area": lambda: area(arrays), "overview": lambda: overview(arrays),
             "analysis": lambda: analysis(arrays), "curve": lambda: curve(data),
             # the paper's method diagram is shipped as it is (a 600 dpi PNG)
             "diagram": lambda: shutil.copyfile(args.paper_repo / "paper/figures/overview.png",
                                                IMAGES / "method_diagram.png")}
    for name in args.only or steps:
        steps[name]()


if __name__ == "__main__":
    main()
