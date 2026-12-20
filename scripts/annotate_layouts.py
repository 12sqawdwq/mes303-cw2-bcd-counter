# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "matplotlib>=3.9",
#     "numpy>=2.0",
#     "pillow>=10.0",
# ]
# ///
"""Generate engineering-annotated layout figures for Task 2 (JKFF) and Task 3 (BCD).

Outputs:
  - figures/task2/jkff_layout_annotated.pdf
  - figures/task3/bcd_layout_annotated.pdf

Pass --preview-dir <dir> to also write PNG previews for quick visual inspection.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

# Palette matching clean IEEE-style blueprint annotations on white paper
INK = "#1E293B"
MUTED = "#475569"
ACCENT = "#0284C7"
HIGHLIGHT = "#F59E0B"
BORDER = "#CBD5E1"
PASS_GREEN = "#059669"


def autocrop_dark(arr: np.ndarray, threshold: int = 18, pad: int = 2, min_frac: float = 0.01) -> np.ndarray:
    """Trim pure-black outer margins and stray 1-px noise rows/cols around a Virtuoso layout."""
    rgb = arr[..., :3]
    mask = rgb.max(axis=2) > threshold
    if not mask.any():
        return arr
    row_frac = mask.mean(axis=1)
    col_frac = mask.mean(axis=0)
    ys = np.where(row_frac > min_frac)[0]
    xs = np.where(col_frac > min_frac)[0]
    if ys.size == 0 or xs.size == 0:
        ys, xs = np.where(mask)
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(arr.shape[0], int(ys.max()) + pad + 1)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(arr.shape[1], int(xs.max()) + pad + 1)
    return arr[y0:y1, x0:x1]


def lift_brightness(arr: np.ndarray, gamma: float = 0.78) -> np.ndarray:
    """Slightly lift dark blues/reds so printed/white-page contrast improves."""
    rgb = arr[..., :3].astype(np.float32) / 255.0
    lifted = np.clip(rgb, 0.0, 1.0) ** gamma
    return (lifted * 255.0).astype(np.uint8)


def load_layout(rel_path: str, crop: bool = True, gamma: float = 0.78) -> np.ndarray:
    img = Image.open(ROOT / rel_path).convert("RGB")
    arr = np.asarray(img)
    if crop:
        arr = autocrop_dark(arr)
    if gamma is not None:
        arr = lift_brightness(arr, gamma=gamma)
    return arr


def draw_dim_h(ax, x0, x1, y, label, text_offset=0.04, color=INK, fontsize=8.5):
    ax.annotate(
        "",
        xy=(x1, y),
        xytext=(x0, y),
        arrowprops=dict(arrowstyle="<->", color=color, lw=0.9, shrinkA=0, shrinkB=0),
        clip_on=False,
    )
    ax.plot([x0, x0], [y - 0.025, y + 0.025], color=color, lw=0.8, clip_on=False)
    ax.plot([x1, x1], [y - 0.025, y + 0.025], color=color, lw=0.8, clip_on=False)
    ax.text(
        (x0 + x1) / 2,
        y + text_offset,
        label,
        ha="center",
        va="bottom" if text_offset >= 0 else "top",
        fontsize=fontsize,
        color=color,
        fontweight="semibold",
        clip_on=False,
    )


def draw_dim_v(ax, x, y0, y1, label, text_offset=-0.025, color=INK, fontsize=8.5):
    ax.annotate(
        "",
        xy=(x, y1),
        xytext=(x, y0),
        arrowprops=dict(arrowstyle="<->", color=color, lw=0.9, shrinkA=0, shrinkB=0),
        clip_on=False,
    )
    ax.plot([x - 0.015, x + 0.015], [y0, y0], color=color, lw=0.8, clip_on=False)
    ax.plot([x - 0.015, x + 0.015], [y1, y1], color=color, lw=0.8, clip_on=False)
    ax.text(
        x + text_offset,
        (y0 + y1) / 2,
        label,
        ha="right" if text_offset < 0 else "left",
        va="center",
        rotation=90,
        fontsize=fontsize,
        color=color,
        fontweight="semibold",
        clip_on=False,
    )


def build_jkff(preview_dir: Path | None) -> Path:
    raw = np.asarray(Image.open(ROOT / "figures/task2/jkff_layout.png").convert("RGB"))
    arr = lift_brightness(autocrop_dark(raw, threshold=25, pad=2, min_frac=0.05), gamma=0.76)

    fig = plt.figure(figsize=(7.2, 2.55), dpi=300, facecolor="white")
    ax = fig.add_axes([0.08, 0.22, 0.88, 0.50])
    ax.imshow(arr, aspect="auto", extent=[0, 16.4, 0, 3.2], interpolation="nearest")
    ax.set_xlim(0, 16.4)
    ax.set_ylim(0, 3.2)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor(INK)
        sp.set_linewidth(0.7)

    # Subtle N-well boundary guide (y = 1.6 um)
    ax.axhline(1.6, color="#E2E8F0", lw=0.5, ls=":", alpha=0.65)

    # Top dimension bar: total cell width
    ax.annotate(
        "",
        xy=(16.4, 3.65),
        xytext=(0.0, 3.65),
        arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9, shrinkA=0, shrinkB=0),
        annotation_clip=False,
    )
    ax.plot([0, 0], [3.35, 3.85], color=INK, lw=0.8, clip_on=False)
    ax.plot([16.4, 16.4], [3.35, 3.85], color=INK, lw=0.8, clip_on=False)
    ax.text(
        8.2,
        3.82,
        "16.40 µm  (Area: 52.5 µm²  |  Single-row abutted cells)",
        ha="center",
        va="bottom",
        fontsize=8.2,
        fontweight="semibold",
        color=INK,
        clip_on=False,
    )

    # Left dimension bar: row height
    ax.annotate(
        "",
        xy=(-0.45, 3.2),
        xytext=(-0.45, 0.0),
        arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9, shrinkA=0, shrinkB=0),
        annotation_clip=False,
    )
    ax.plot([-0.68, -0.22], [0, 0], color=INK, lw=0.8, clip_on=False)
    ax.plot([-0.68, -0.22], [3.2, 3.2], color=INK, lw=0.8, clip_on=False)
    ax.text(
        -0.78,
        1.6,
        "3.20 µm",
        ha="right",
        va="center",
        rotation=90,
        fontsize=8.0,
        fontweight="semibold",
        color=INK,
        clip_on=False,
    )

    # Bottom callouts (on white margin, zero clutter inside layout)
    callouts_bottom = [
        (2.4, 0.22, 2.4, -0.58, "M1 GND rail\n(y = 0.0–0.4 µm)"),
        (8.2, 1.40, 8.2, -0.58, "Metal3 inter-cell buses\n(X, XB, PULSE, CLK)"),
        (13.6, 1.60, 13.6, -0.58, "N-well split y = 1.6 µm\n(PMOS above / NMOS below)"),
    ]
    for tx, ty, bx, by, text in callouts_bottom:
        ax.annotate(
            text,
            xy=(tx, ty),
            xytext=(bx, by),
            ha="center",
            va="top",
            fontsize=6.7,
            color=MUTED,
            arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.75, shrinkA=1, shrinkB=1),
            annotation_clip=False,
        )

    # Top-left / top-right rail callouts
    ax.text(
        0.1,
        3.26,
        "M1 VDD rail (y = 2.8–3.2 µm)",
        ha="left",
        va="bottom",
        fontsize=6.6,
        color=ACCENT,
        fontweight="semibold",
        clip_on=False,
    )
    ax.text(
        16.3,
        3.26,
        "GPDK045 v6.0 · 45 nm",
        ha="right",
        va="bottom",
        fontsize=6.6,
        color=MUTED,
        clip_on=False,
    )

    out_pdf = ROOT / "figures/task2/jkff_layout_annotated.pdf"
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.06)
    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        fig.savefig(preview_dir / "jkff_preview.png", dpi=180, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    return out_pdf


def build_bcd(preview_dir: Path | None) -> Path:
    full_arr = load_layout("figures/task3/bcd_layout.png", crop=True, gamma=0.75)
    # Rotate 90° clockwise so the 71.6 µm row stands vertically along the left column.
    # After rot90(k=-1): original x=0 (left end, logic/FF0) is at the top (y=71.6).
    vert_arr = np.rot90(full_arr, k=-1)

    left_hi = load_layout("figures/task3/bcd_layout_left.png", crop=True, gamma=0.75)
    # Take the first 58% of the left half for a clear, high-resolution zoom view
    z_end = int(left_hi.shape[1] * 0.58)
    zoom_arr = left_hi[:, :z_end]

    # Clean, high-contrast DRC & LVS excerpts from the original PVS screenshot
    pvs_img = np.asarray(Image.open(ROOT / "figures/task3/bcd_drc_lvs_pass.png").convert("RGB"))
    # Crop DRC summary lines (top block), LVS comparison block (middle), and match stats
    drc_crop = pvs_img[8:116, 0:460]
    lvs_crop = pvs_img[178:302, 0:460]
    match_crop = pvs_img[412:518, 0:460]

    fig = plt.figure(figsize=(7.4, 8.3), dpi=300, facecolor="white")

    # Panel title strip (non-overlapping)
    fig.text(
        0.142,
        0.985,
        "(a) Full Row\n(vertical)",
        fontsize=8.0,
        fontweight="bold",
        color=INK,
        va="top",
        ha="center",
    )
    fig.text(
        0.26,
        0.968,
        "(b) Enlarged Layout Detail & Layer Callouts",
        fontsize=8.5,
        fontweight="bold",
        color=INK,
        va="top",
    )

    # --- Left column: vertical full row ---
    ax_v = fig.add_axes([0.105, 0.06, 0.075, 0.85])
    ax_v.imshow(vert_arr, aspect="auto", extent=[0, 3.2, 0, 71.6], interpolation="nearest")
    ax_v.set_xlim(0, 3.2)
    ax_v.set_ylim(0, 71.6)
    ax_v.set_xticks([])
    ax_v.set_yticks([])
    for sp in ax_v.spines.values():
        sp.set_edgecolor(INK)
        sp.set_linewidth(0.75)

    # Row-height width bracket at top
    ax_v.annotate(
        "",
        xy=(3.2, 72.7),
        xytext=(0, 72.7),
        arrowprops=dict(arrowstyle="<->", color=INK, lw=0.8, shrinkA=0, shrinkB=0),
        annotation_clip=False,
    )
    ax_v.text(
        1.6,
        73.3,
        "3.20 µm",
        ha="center",
        va="bottom",
        fontsize=6.8,
        fontweight="semibold",
        color=INK,
        clip_on=False,
    )

    # Total length dimension on far left
    ax_v.annotate(
        "",
        xy=(-1.75, 71.6),
        xytext=(-1.75, 0.0),
        arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9, shrinkA=0, shrinkB=0),
        annotation_clip=False,
    )
    ax_v.plot([-2.15, -1.35], [0, 0], color=INK, lw=0.8, clip_on=False)
    ax_v.plot([-2.15, -1.35], [71.6, 71.6], color=INK, lw=0.8, clip_on=False)
    ax_v.text(
        -2.35,
        35.8,
        "71.60 µm total row length  (229.1 µm²)",
        ha="right",
        va="center",
        rotation=90,
        fontsize=7.8,
        fontweight="semibold",
        color=INK,
        clip_on=False,
    )

    # Functional block brackets along right edge of vertical bar
    # 4 JKFFs (4 * 16.4 = 65.6 µm) + 3 NAND2-INV pairs (6.0 µm)
    ax_v.plot([3.35, 3.65], [71.6, 71.6], color=ACCENT, lw=0.7, clip_on=False)
    ax_v.plot([3.35, 3.65], [6.0, 6.0], color=ACCENT, lw=0.7, clip_on=False)
    ax_v.plot([3.65, 3.65], [6.0, 71.6], color=ACCENT, lw=0.7, clip_on=False)
    ax_v.text(
        3.95,
        38.8,
        "4 × JKFF (65.6 µm)",
        ha="left",
        va="center",
        rotation=-90,
        fontsize=6.5,
        color=ACCENT,
        fontweight="semibold",
        clip_on=False,
    )
    ax_v.plot([3.35, 3.65], [0.0, 0.0], color=PASS_GREEN, lw=0.7, clip_on=False)
    ax_v.plot([3.65, 3.65], [0.0, 6.0], color=PASS_GREEN, lw=0.7, clip_on=False)
    ax_v.text(
        3.95,
        3.0,
        "Logic\n6.0 µm",
        ha="left",
        va="center",
        fontsize=5.8,
        color=PASS_GREEN,
        fontweight="semibold",
        clip_on=False,
    )

    # Highlight zoom window on the vertical row (roughly top 29% = left ~21 µm)
    zoom_y_top = 71.6
    zoom_y_bot = 71.6 - 20.8
    zoom_rect = patches.Rectangle(
        (0.0, zoom_y_bot),
        3.2,
        zoom_y_top - zoom_y_bot,
        linewidth=1.35,
        edgecolor=HIGHLIGHT,
        facecolor="none",
        linestyle="--",
        zorder=5,
    )
    ax_v.add_patch(zoom_rect)

    # Rail labels at the bottom of the vertical column
    ax_v.text(
        1.6,
        -1.3,
        "GND | VDD",
        ha="center",
        va="top",
        fontsize=6.2,
        color=MUTED,
        clip_on=False,
    )

    # --- Top-right panel: enlarged detail ---
    ax_z = fig.add_axes([0.26, 0.64, 0.70, 0.24])
    ax_z.imshow(zoom_arr, aspect="auto", extent=[0, 100, 0, 3.2], interpolation="nearest")
    ax_z.set_xlim(0, 100)
    ax_z.set_ylim(0, 3.2)
    ax_z.set_xticks([])
    ax_z.set_yticks([])
    for sp in ax_z.spines.values():
        sp.set_edgecolor(HIGHLIGHT)
        sp.set_linewidth(1.1)

    # Callouts above & below the enlarged strip
    ax_z.text(
        0.5,
        3.35,
        "M1 VDD rail (y = 2.8–3.2 µm) with N+ well taps",
        ha="left",
        va="bottom",
        fontsize=6.9,
        color=ACCENT,
        fontweight="semibold",
        clip_on=False,
    )
    ax_z.text(
        99.5,
        3.35,
        "Scale: ~1.9 in zoomed view",
        ha="right",
        va="bottom",
        fontsize=6.5,
        color=MUTED,
        clip_on=False,
    )
    ax_z.annotate(
        "M1 GND rail (y = 0.0–0.4 µm)",
        xy=(18, 0.18),
        xytext=(18, -0.58),
        ha="center",
        va="top",
        fontsize=6.8,
        color=MUTED,
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.75),
        annotation_clip=False,
    )
    ax_z.annotate(
        "Metal3 11-net shared routing channel",
        xy=(56, 1.85),
        xytext=(58, -0.58),
        ha="center",
        va="top",
        fontsize=6.8,
        color=MUTED,
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.75),
        annotation_clip=False,
    )
    ax_z.annotate(
        "Vertical M2 pins",
        xy=(88, 1.25),
        xytext=(88, -0.58),
        ha="center",
        va="top",
        fontsize=6.8,
        color=MUTED,
        arrowprops=dict(arrowstyle="->", color=ACCENT, lw=0.75),
        annotation_clip=False,
    )

    # Dashed connector lines from vertical zoom box to top-right panel
    con_top = patches.ConnectionPatch(
        xyA=(3.2, zoom_y_top),
        coordsA=ax_v.transData,
        xyB=(0, 3.2),
        coordsB=ax_z.transData,
        color=HIGHLIGHT,
        lw=0.95,
        ls="--",
    )
    con_bot = patches.ConnectionPatch(
        xyA=(3.2, zoom_y_bot),
        coordsA=ax_v.transData,
        xyB=(0, 0.0),
        coordsB=ax_z.transData,
        color=HIGHLIGHT,
        lw=0.95,
        ls="--",
    )
    fig.add_artist(con_top)
    fig.add_artist(con_bot)

    # --- Mid-right panel: concise key metrics bar ---
    ax_info = fig.add_axes([0.26, 0.495, 0.70, 0.068])
    ax_info.set_axis_off()
    box = patches.FancyBboxPatch(
        (0.0, 0.06),
        1.0,
        0.88,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor="#F8FAFC",
        edgecolor=BORDER,
        linewidth=0.8,
        transform=ax_info.transAxes,
    )
    ax_info.add_patch(box)
    metrics = [
        ("Row Pitch", "3.20 µm (0.20 grid)"),
        ("Footprint", "71.6 × 3.2 µm (229 µm²)"),
        ("Clock Skew (post)", "0.26 ps (4 FFs)"),
        ("fmax (post-layout)", "2.25 GHz (445 ps)"),
    ]
    for idx, (k, v) in enumerate(metrics):
        x = 0.025 + idx * 0.248
        ax_info.text(x, 0.67, k, fontsize=5.9, color=MUTED, fontweight="semibold", transform=ax_info.transAxes)
        ax_info.text(x, 0.27, v, fontsize=6.1, color=INK, fontweight="bold", transform=ax_info.transAxes)

    # --- Bottom-right panel: crisp cropped PVS DRC & LVS verification ---
    fig.text(
        0.26,
        0.462,
        "(c) PVS Physical Verification Summary — DRC Clean & LVS Match",
        fontsize=8.5,
        fontweight="bold",
        color=INK,
        va="top",
    )

    pvs_frame = patches.FancyBboxPatch(
        (0.26, 0.06),
        0.70,
        0.378,
        boxstyle="round,pad=0.005,rounding_size=0.01",
        facecolor="white",
        edgecolor=BORDER,
        linewidth=0.9,
        transform=fig.transFigure,
        zorder=0,
    )
    fig.add_artist(pvs_frame)

    ax_drc = fig.add_axes([0.275, 0.305, 0.67, 0.112])
    ax_drc.imshow(drc_crop, interpolation="lanczos", aspect="auto")
    ax_drc.set_axis_off()
    ax_drc.set_title("DRC Summary  —  562 checks, 0 violations", loc="left", fontsize=6.9, fontweight="semibold", color=PASS_GREEN, pad=2)

    ax_lvs = fig.add_axes([0.275, 0.180, 0.67, 0.105])
    ax_lvs.imshow(lvs_crop, interpolation="lanczos", aspect="auto")
    ax_lvs.set_axis_off()
    ax_lvs.set_title("LVS Comparison  —  Top Cell BCD <vs> BCD: MATCH", loc="left", fontsize=6.9, fontweight="semibold", color=PASS_GREEN, pad=2)

    ax_match = fig.add_axes([0.275, 0.072, 0.67, 0.088])
    ax_match.imshow(match_crop, interpolation="lanczos", aspect="auto")
    ax_match.set_axis_off()
    ax_match.set_title("Cell Match Statistics  —  0 mismatches, 0 parameter errors", loc="left", fontsize=6.9, fontweight="semibold", color=PASS_GREEN, pad=2)

    out_pdf = ROOT / "figures/task3/bcd_layout_annotated.pdf"
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.06)
    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        fig.savefig(preview_dir / "bcd_preview.png", dpi=180, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    return out_pdf


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview-dir", type=Path, default=None)
    args = parser.parse_args()
    out_jk = build_jkff(args.preview_dir)
    out_bcd = build_bcd(args.preview_dir)
    print(f"Wrote {out_jk.relative_to(ROOT)}")
    print(f"Wrote {out_bcd.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
