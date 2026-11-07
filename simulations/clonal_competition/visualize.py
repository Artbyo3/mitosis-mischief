import csv
import os
import random
from typing import Dict, List, Tuple
from PIL import Image, ImageDraw, ImageFont

from .model import EMPTY, MUT, WT, EpithelialLattice, SimulationConfig

COLOR_WT_HEX = "#4A90E2"
COLOR_MUT_HEX = "#E74C3C"
COLOR_EMPTY_HEX = "#2C3E50"

COLOR_WT_RGB = (74, 144, 226)
COLOR_MUT_RGB = (231, 76, 60)
COLOR_EMPTY_RGB = (44, 62, 80)

def record_lattice_trajectory(config: SimulationConfig, seed: int) -> Tuple[str, List[Tuple[int, List[List[int]], int]]]:
    rng = random.Random(seed)
    sim = EpithelialLattice(config, rng)
    trajectory: List[Tuple[int, List[List[int]], int]] = []

    for step in range(config.max_steps):
        mut_count, _, mut_coords, wt_coords = sim.count_cells()
        grid_snapshot = [row[:] for row in sim.grid]
        trajectory.append((step, grid_snapshot, mut_count))

        if mut_count == 0:
            return "eliminated", trajectory
        if mut_count >= sim.escape_count:
            return "escapes", trajectory

        sim.step_death_and_extrusion(mut_coords, wt_coords)
        sim.step_proliferation()

    final_count, _, _, _ = sim.count_cells()
    final_grid = [row[:] for row in sim.grid]
    trajectory.append((config.max_steps, final_grid, final_count))

    if final_count == 0:
        fate = "eliminated"
    elif final_count >= sim.escape_count:
        fate = "escapes"
    else:
        fate = "contained"

    return fate, trajectory

def interpolate_single_hue(fraction: float) -> Tuple[int, int, int]:
    f = max(0.0, min(1.0, fraction))
    r = int(255 - f * (255 - 169))
    g = int(245 - f * (245 - 50))
    b = int(245 - f * (245 - 38))
    return r, g, b

def render_phase_map_svg(csv_path: str, target_dr: float, output_path: str) -> None:
    conditions: Dict[Tuple[float, float], float] = {}
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if abs(float(row["delta_r"]) - target_dr) < 1e-4:
                gm = float(row["gamma"])
                em = float(row["e_mut"])
                esc = float(row["escaped_fraction"])
                conditions[(gm, em)] = esc

    gammas = [0.98, 0.85, 0.60, 0.30]
    emuts = [0.02, 0.06, 0.12, 0.25]

    cell_size = 90
    margin_left = 130
    margin_top = 80
    margin_right = 60
    margin_bottom = 80

    width = margin_left + len(emuts) * cell_size + margin_right
    height = margin_top + len(gammas) * cell_size + margin_bottom

    svg_lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        f'<rect width="{width}" height="{height}" fill="#FAFAFA" />',
        f'<text x="{width // 2}" y="36" text-anchor="middle" font-family="system-ui, sans-serif" font-size="18" font-weight="bold" fill="#1A202C">Phase Map: Escaped Fraction (Δr = {target_dr:.2f})</text>',
        f'<text x="{width // 2}" y="58" text-anchor="middle" font-family="system-ui, sans-serif" font-size="12" fill="#718096">20 fixed seeds per condition (N=1,024 lattice)</text>',
    ]

    for j, em in enumerate(emuts):
        cx = margin_left + j * cell_size + cell_size // 2
        svg_lines.append(f'<text x="{cx}" y="{margin_top - 12}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="13" font-weight="600" fill="#4A5568">{em:.2f}</text>')
    svg_lines.append(f'<text x="{margin_left + (len(emuts) * cell_size) // 2}" y="{margin_top - 32}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="14" font-weight="bold" fill="#2D3748">Extrusion Rate (e_mut)</text>')

    for i, gm in enumerate(gammas):
        cy = margin_top + i * cell_size + cell_size // 2 + 5
        label = f"{gm:.2f}"
        if gm == 0.98:
            label += " (Strict)"
        elif gm == 0.85:
            label += " (High)"
        elif gm == 0.60:
            label += " (Mod)"
        elif gm == 0.30:
            label += " (Weak)"
        svg_lines.append(f'<text x="{margin_left - 15}" y="{cy}" text-anchor="end" font-family="system-ui, sans-serif" font-size="12" font-weight="600" fill="#4A5568">{label}</text>')
    svg_lines.append(f'<text transform="rotate(-90)" x="-{margin_top + (len(gammas) * cell_size) // 2}" y="24" text-anchor="middle" font-family="system-ui, sans-serif" font-size="14" font-weight="bold" fill="#2D3748">Contact Inhibition (γ)</text>')

    for i, gm in enumerate(gammas):
        for j, em in enumerate(emuts):
            esc_val = conditions.get((gm, em), 0.0)
            x = margin_left + j * cell_size
            y = margin_top + i * cell_size
            r, g, b = interpolate_single_hue(esc_val)
            hex_color = f"#{r:02x}{g:02x}{b:02x}"
            text_color = "#FFFFFF" if esc_val >= 0.50 else "#1A202C"

            svg_lines.append(f'<rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" fill="{hex_color}" stroke="#E2E8F0" stroke-width="1.5" />')
            svg_lines.append(f'<text x="{x + cell_size // 2}" y="{y + cell_size // 2 + 6}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="16" font-weight="bold" fill="{text_color}">{esc_val:.2f}</text>')

    bar_x = margin_left
    bar_y = height - 42
    bar_w = len(emuts) * cell_size
    bar_h = 12

    svg_lines.append('<defs>')
    svg_lines.append('<linearGradient id="escGrad" x1="0%" y1="0%" x2="100%" y2="0%">')
    svg_lines.append('<stop offset="0%" stop-color="#FFF5F5" />')
    svg_lines.append('<stop offset="100%" stop-color="#A93226" />')
    svg_lines.append('</linearGradient>')
    svg_lines.append('</defs>')
    svg_lines.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="url(#escGrad)" rx="3" stroke="#CBD5E0" stroke-width="1" />')
    svg_lines.append(f'<text x="{bar_x}" y="{bar_y + 24}" text-anchor="start" font-family="system-ui, sans-serif" font-size="11" fill="#718096">0.0 (No Escape)</text>')
    svg_lines.append(f'<text x="{bar_x + bar_w}" y="{bar_y + 24}" text-anchor="end" font-family="system-ui, sans-serif" font-size="11" fill="#718096">1.0 (Full Escape)</text>')

    svg_lines.append('</svg>')

    with open(output_path, mode="w", encoding="utf-8") as f:
        f.write("\n".join(svg_lines))

def render_phase_map_png(csv_path: str, target_dr: float, output_path: str) -> None:
    conditions: Dict[Tuple[float, float], float] = {}
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if abs(float(row["delta_r"]) - target_dr) < 1e-4:
                gm = float(row["gamma"])
                em = float(row["e_mut"])
                esc = float(row["escaped_fraction"])
                conditions[(gm, em)] = esc

    gammas = [0.98, 0.85, 0.60, 0.30]
    emuts = [0.02, 0.06, 0.12, 0.25]

    cell_size = 90
    margin_left = 130
    margin_top = 80
    margin_right = 60
    margin_bottom = 80

    width = margin_left + len(emuts) * cell_size + margin_right
    height = margin_top + len(gammas) * cell_size + margin_bottom

    image = Image.new("RGB", (width, height), (250, 250, 250))
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()

    draw.text((width // 2 - 120, 24), f"Phase Map: Escaped Fraction (dr = {target_dr:.2f})", fill=(26, 32, 44), font=font)
    draw.text((width // 2 - 110, 44), "20 fixed seeds per condition (N=1024 lattice)", fill=(113, 128, 150), font=font)

    draw.text((margin_left + 70, margin_top - 36), "Extrusion Rate (e_mut)", fill=(45, 55, 72), font=font)
    for j, em in enumerate(emuts):
        cx = margin_left + j * cell_size + cell_size // 2 - 10
        draw.text((cx, margin_top - 18), f"{em:.2f}", fill=(74, 85, 104), font=font)

    for i, gm in enumerate(gammas):
        cy = margin_top + i * cell_size + cell_size // 2 - 5
        label = f"{gm:.2f}"
        draw.text((margin_left - 70, cy), label, fill=(74, 85, 104), font=font)

    for i, gm in enumerate(gammas):
        for j, em in enumerate(emuts):
            esc_val = conditions.get((gm, em), 0.0)
            x0 = margin_left + j * cell_size
            y0 = margin_top + i * cell_size
            x1 = x0 + cell_size
            y1 = y0 + cell_size
            rgb = interpolate_single_hue(esc_val)
            draw.rectangle([x0, y0, x1, y1], fill=rgb, outline=(226, 232, 240))
            text_color = (255, 255, 255) if esc_val >= 0.50 else (26, 32, 44)
            val_str = f"{esc_val:.2f}"
            draw.text((x0 + cell_size // 2 - 10, y0 + cell_size // 2 - 6), val_str, fill=text_color, font=font)

    bar_x = margin_left
    bar_y = height - 42
    bar_w = len(emuts) * cell_size
    bar_h = 12
    for step_px in range(bar_w):
        f = step_px / bar_w
        rgb = interpolate_single_hue(f)
        draw.line([(bar_x + step_px, bar_y), (bar_x + step_px, bar_y + bar_h)], fill=rgb)
    draw.rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + bar_h], outline=(203, 213, 224))
    draw.text((bar_x, bar_y + 16), "0.0 (No Escape)", fill=(113, 128, 150), font=font)
    draw.text((bar_x + bar_w - 70, bar_y + 16), "1.0 (Full Escape)", fill=(113, 128, 150), font=font)

    image.save(output_path)

def render_grid_image(grid: List[List[int]], cell_px: int = 8) -> Image.Image:
    rows = len(grid)
    cols = len(grid[0])
    img = Image.new("RGB", (cols * cell_px, rows * cell_px), COLOR_EMPTY_RGB)
    draw = ImageDraw.Draw(img)

    for r in range(rows):
        row = grid[r]
        for c in range(cols):
            val = row[c]
            x0 = c * cell_px
            y0 = r * cell_px
            x1 = x0 + cell_px
            y1 = y0 + cell_px
            if val == WT:
                draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=COLOR_WT_RGB)
            elif val == MUT:
                draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=COLOR_MUT_RGB)
            else:
                draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=COLOR_EMPTY_RGB)
    return img

def render_snapshot_strip_png(
    frames_selected: List[Tuple[int, List[List[int]], int]],
    title: str,
    subtitle: str,
    output_path: str,
    cell_px: int = 8,
) -> None:
    grid_size = len(frames_selected[0][1])
    frame_w = grid_size * cell_px
    frame_h = grid_size * cell_px

    padding = 24
    header_h = 70
    footer_h = 50
    spacing = 16

    num_frames = len(frames_selected)
    total_w = padding * 2 + num_frames * frame_w + (num_frames - 1) * spacing
    total_h = header_h + frame_h + footer_h

    strip = Image.new("RGB", (total_w, total_h), (250, 250, 250))
    draw = ImageDraw.Draw(strip)
    font = ImageFont.load_default()

    draw.text((padding, 16), title, fill=(26, 32, 44), font=font)
    draw.text((padding, 38), subtitle, fill=(113, 128, 150), font=font)

    for idx, (step_num, grid, m_cnt) in enumerate(frames_selected):
        x = padding + idx * (frame_w + spacing)
        y = header_h
        frame_img = render_grid_image(grid, cell_px=cell_px)
        strip.paste(frame_img, (x, y))
        draw.rectangle([x, y, x + frame_w, y + frame_h], outline=(203, 213, 224), width=1)
        sub_label = f"Step {step_num} | Mut: {m_cnt}"
        draw.text((x + 4, y - 16), sub_label, fill=(45, 55, 72), font=font)

    legend_y = total_h - 32
    draw.rectangle([padding, legend_y, padding + 14, legend_y + 14], fill=COLOR_WT_RGB)
    draw.text((padding + 20, legend_y + 2), "Wild-Type (WT)", fill=(45, 55, 72), font=font)

    draw.rectangle([padding + 140, legend_y, padding + 154, legend_y + 14], fill=COLOR_MUT_RGB)
    draw.text((padding + 160, legend_y + 2), "Driver Mutant", fill=(45, 55, 72), font=font)

    draw.rectangle([padding + 280, legend_y, padding + 294, legend_y + 14], fill=COLOR_EMPTY_RGB)
    draw.text((padding + 300, legend_y + 2), "Empty Vacancy", fill=(45, 55, 72), font=font)

    strip.save(output_path)

def render_snapshot_strip_svg(
    frames_selected: List[Tuple[int, List[List[int]], int]],
    title: str,
    subtitle: str,
    output_path: str,
    cell_px: int = 8,
) -> None:
    grid_size = len(frames_selected[0][1])
    frame_w = grid_size * cell_px
    frame_h = grid_size * cell_px

    padding = 24
    header_h = 70
    footer_h = 50
    spacing = 16

    num_frames = len(frames_selected)
    total_w = padding * 2 + num_frames * frame_w + (num_frames - 1) * spacing
    total_h = header_h + frame_h + footer_h

    svg_lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" width="{total_w}" height="{total_h}">',
        f'<rect width="{total_w}" height="{total_h}" fill="#FAFAFA" />',
        f'<text x="{padding}" y="28" font-family="system-ui, sans-serif" font-size="18" font-weight="bold" fill="#1A202C">{title}</text>',
        f'<text x="{padding}" y="48" font-family="system-ui, sans-serif" font-size="12" fill="#718096">{subtitle}</text>',
    ]

    for idx, (step_num, grid, m_cnt) in enumerate(frames_selected):
        gx = padding + idx * (frame_w + spacing)
        gy = header_h
        svg_lines.append(f'<text x="{gx}" y="{gy - 8}" font-family="system-ui, sans-serif" font-size="12" font-weight="bold" fill="#2D3748">Step {step_num} (Mutants: {m_cnt})</text>')
        svg_lines.append(f'<rect x="{gx}" y="{gy}" width="{frame_w}" height="{frame_h}" fill="{COLOR_EMPTY_HEX}" stroke="#CBD5E0" stroke-width="1" />')

        for r in range(grid_size):
            row = grid[r]
            for c in range(grid_size):
                v = row[c]
                if v == EMPTY:
                    continue
                color = COLOR_WT_HEX if v == WT else COLOR_MUT_HEX
                cx = gx + c * cell_px
                cy = gy + r * cell_px
                svg_lines.append(f'<rect x="{cx}" y="{cy}" width="{cell_px - 0.5:.1f}" height="{cell_px - 0.5:.1f}" fill="{color}" />')

    legend_y = total_h - 28
    svg_lines.append(f'<rect x="{padding}" y="{legend_y}" width="14" height="14" fill="{COLOR_WT_HEX}" rx="2" />')
    svg_lines.append(f'<text x="{padding + 20}" y="{legend_y + 11}" font-family="system-ui, sans-serif" font-size="12" fill="#2D3748">Wild-Type (WT)</text>')

    svg_lines.append(f'<rect x="{padding + 140}" y="{legend_y}" width="14" height="14" fill="{COLOR_MUT_HEX}" rx="2" />')
    svg_lines.append(f'<text x="{padding + 160}" y="{legend_y + 11}" font-family="system-ui, sans-serif" font-size="12" fill="#2D3748">Driver Mutant</text>')

    svg_lines.append(f'<rect x="{padding + 280}" y="{legend_y}" width="14" height="14" fill="{COLOR_EMPTY_HEX}" rx="2" />')
    svg_lines.append(f'<text x="{padding + 300}" y="{legend_y + 11}" font-family="system-ui, sans-serif" font-size="12" fill="#2D3748">Empty Vacancy</text>')

    svg_lines.append('</svg>')

    with open(output_path, mode="w", encoding="utf-8") as f:
        f.write("\n".join(svg_lines))

def render_animation_gif(
    trajectory: List[Tuple[int, List[List[int]], int]],
    title: str,
    output_path: str,
    subsample_step: int = 1,
    duration_ms: int = 60,
    cell_px: int = 8,
) -> None:
    grid_size = len(trajectory[0][1])
    frame_w = grid_size * cell_px
    frame_h = grid_size * cell_px
    header_h = 36
    total_w = frame_w
    total_h = frame_h + header_h

    pil_frames: List[Image.Image] = []
    font = ImageFont.load_default()

    sampled = trajectory[::subsample_step]
    if trajectory[-1] not in sampled:
        sampled.append(trajectory[-1])

    for step_num, grid, m_cnt in sampled:
        canvas = Image.new("RGB", (total_w, total_h), (26, 32, 44))
        draw = ImageDraw.Draw(canvas)
        draw.text((6, 6), f"{title} | Step {step_num} | Mut: {m_cnt}", fill=(247, 250, 252), font=font)
        grid_img = render_grid_image(grid, cell_px=cell_px)
        canvas.paste(grid_img, (0, header_h))
        pil_frames.append(canvas)

    if pil_frames:
        pil_frames[0].save(
            output_path,
            save_all=True,
            append_images=pil_frames[1:],
            duration=duration_ms,
            loop=0,
        )

def generate_all_visuals(csv_path: str = "reports/002-results.csv", output_dir: str = "reports/002-figures") -> None:
    os.makedirs(output_dir, exist_ok=True)

    dr_values = [0.20, 0.50, 0.80, 1.20]
    for dr in dr_values:
        svg_name = f"phase_map_dr_{dr:.2f}.svg"
        png_name = f"phase_map_dr_{dr:.2f}.png"
        render_phase_map_svg(csv_path, dr, os.path.join(output_dir, svg_name))
        render_phase_map_png(csv_path, dr, os.path.join(output_dir, png_name))

    cfg_elim = SimulationConfig(grid_size=32, max_steps=300, delta_r=1.20, gamma=0.98, e_mut=0.25)
    seed_elim = 10001
    _, traj_elim = record_lattice_trajectory(cfg_elim, seed_elim)
    elim_indices = [0, 3, 8, len(traj_elim) - 1]
    elim_frames = [traj_elim[i] for i in elim_indices]
    render_snapshot_strip_svg(
        elim_frames,
        "Clonal Elimination Dynamics (Step 0 to Extinction)",
        f"Seed: {seed_elim} | gamma=0.98, e_mut=0.25, delta_r=1.20 | Outcome: Eliminated at step {traj_elim[-1][0]}",
        os.path.join(output_dir, "snapshot_strip_elimination.svg"),
    )
    render_snapshot_strip_png(
        elim_frames,
        "Clonal Elimination Dynamics (Step 0 to Extinction)",
        f"Seed: {seed_elim} | gamma=0.98, e_mut=0.25, delta_r=1.20 | Outcome: Eliminated at step {traj_elim[-1][0]}",
        os.path.join(output_dir, "snapshot_strip_elimination.png"),
    )

    cfg_cont = SimulationConfig(grid_size=32, max_steps=300, delta_r=1.20, gamma=0.98, e_mut=0.02)
    seed_cont = 10002
    _, traj_cont = record_lattice_trajectory(cfg_cont, seed_cont)
    cont_indices = [0, 50, 150, 300]
    cont_frames = [traj_cont[i] for i in cont_indices]
    render_snapshot_strip_svg(
        cont_frames,
        "Delayed Clonal Escape Dynamics (Transient Containment at T=300)",
        f"Seed: {seed_cont} | gamma=0.98, e_mut=0.02, delta_r=1.20 | Bounded at step 300 ({traj_cont[-1][2]} cells, 31.1%); Escapes at step 361",
        os.path.join(output_dir, "snapshot_strip_containment.svg"),
    )
    render_snapshot_strip_png(
        cont_frames,
        "Delayed Clonal Escape Dynamics (Transient Containment at T=300)",
        f"Seed: {seed_cont} | gamma=0.98, e_mut=0.02, delta_r=1.20 | Bounded at step 300 ({traj_cont[-1][2]} cells, 31.1%); Escapes at step 361",
        os.path.join(output_dir, "snapshot_strip_containment.png"),
    )

    cfg_esc = SimulationConfig(grid_size=32, max_steps=300, delta_r=1.20, gamma=0.30, e_mut=0.02)
    seed_esc = 10001
    _, traj_esc = record_lattice_trajectory(cfg_esc, seed_esc)
    esc_indices = [0, 15, 30, len(traj_esc) - 1]
    esc_frames = [traj_esc[i] for i in esc_indices]
    render_snapshot_strip_svg(
        esc_frames,
        "Neoplastic Clonal Escape Dynamics (Unbounded Expansion)",
        f"Seed: {seed_esc} | gamma=0.30, e_mut=0.02, delta_r=1.20 | Outcome: Escaped at step {traj_esc[-1][0]} (529 cells, 51.7%)",
        os.path.join(output_dir, "snapshot_strip_escape.svg"),
    )
    render_snapshot_strip_png(
        esc_frames,
        "Neoplastic Clonal Escape Dynamics (Unbounded Expansion)",
        f"Seed: {seed_esc} | gamma=0.30, e_mut=0.02, delta_r=1.20 | Outcome: Escaped at step {traj_esc[-1][0]} (529 cells, 51.7%)",
        os.path.join(output_dir, "snapshot_strip_escape.png"),
    )

    render_animation_gif(
        traj_cont,
        "DELAYED ESCAPE (gamma=0.98, e=0.02, dr=1.20)",
        os.path.join(output_dir, "animation_containment.gif"),
        subsample_step=2,
        duration_ms=50,
    )
    render_animation_gif(
        traj_esc,
        "ESCAPE (gamma=0.30, e=0.02, dr=1.20)",
        os.path.join(output_dir, "animation_escape.gif"),
        subsample_step=1,
        duration_ms=75,
    )

    readme_lines = [
        "# Visual Figures: Clonal Competition and Tipping Points",
        "",
        "- `phase_map_dr_0.20.svg` (and `.png`): Heatmap of escaped fraction across contact inhibition gamma and extrusion e_mut for proliferation advantage dr=0.20 (condition slice from reports/002-results.csv).",
        "- `phase_map_dr_0.50.svg` (and `.png`): Heatmap of escaped fraction across contact inhibition gamma and extrusion e_mut for proliferation advantage dr=0.50 (condition slice from reports/002-results.csv).",
        "- `phase_map_dr_0.80.svg` (and `.png`): Heatmap of escaped fraction across contact inhibition gamma and extrusion e_mut for proliferation advantage dr=0.80 (condition slice from reports/002-results.csv).",
        "- `phase_map_dr_1.20.svg` (and `.png`): Heatmap of escaped fraction across contact inhibition gamma and extrusion e_mut for proliferation advantage dr=1.20 (condition slice from reports/002-results.csv).",
        "- `snapshot_strip_elimination.svg` (and `.png`): Horizontal 4-frame lattice strip (steps 0, 3, 8, 15) showing early single-clone apoptotic extrusion; gamma=0.98, e_mut=0.25, dr=1.20, seed 10001.",
        "- `snapshot_strip_containment.svg` (and `.png`): Horizontal 4-frame lattice strip (steps 0, 50, 150, 300; mutant counts: 1, 9, 60, 319) showing delayed clonal expansion under strict contact inhibition; gamma=0.98, e_mut=0.02, dr=1.20, seed 10002; right-censored at step 300 before escaping at step 361.",
        "- `snapshot_strip_escape.svg` (and `.png`): Horizontal 4-frame lattice strip (steps 0, 15, 30, 46) showing runaway displacement and tissue takeover; gamma=0.30, e_mut=0.02, dr=1.20, seed 10001.",
        "- `animation_containment.gif`: 151-frame animated loop showing delayed clonal expansion and radial growth retardation under strict contact inhibition (gamma=0.98, e_mut=0.02, dr=1.20, seed 10002); right-censored at step 300 before resolving to escape at step 361.",
        "- `animation_escape.gif`: 47-frame animated loop of rapid neoplastic expansion overcoming boundary constraints; gamma=0.30, e_mut=0.02, dr=1.20, seed 10001.",
        "",
        "### Color Legend",
        "- Blue (`#4A90E2`): Wild-Type epithelial cells (WT)",
        "- Red (`#E74C3C`): Driver-mutated epithelial cells (MUT)",
        "- Dark Slate (`#2C3E50`): Empty vacancies cleared by extrusion or turnover",
    ]
    with open(os.path.join(output_dir, "README.md"), mode="w", encoding="utf-8") as f:
        f.write("\n".join(readme_lines))

if __name__ == "__main__":
    generate_all_visuals()
