import json
import os
import sys
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
PETS_DIR = REPO_ROOT / "game_env" / "pets"
ASSETS_DIR = Path(__file__).resolve().parents[1] / "app" / "src" / "main" / "assets"
SPRITES_OUT = ASSETS_DIR / "sprites"

ROWS = ("idle", "walk_l", "walk_r")
COLS = 4


def build_sheet(folder: Path) -> tuple[Image.Image | None, int, int]:
    frames: list[Image.Image] = []
    for row_prefix in ROWS:
        for idx in range(COLS):
            fp = folder / f"{row_prefix}_{idx}.png"
            if not fp.exists():
                return None, 0, 0
            frames.append(Image.open(fp).convert("RGBA"))

    # Use max frame dimensions so every cell fits without clipping
    cell_w = max(im.width for im in frames)
    cell_h = max(im.height for im in frames)
    sheet = Image.new("RGBA", (cell_w * COLS, cell_h * len(ROWS)), (0, 0, 0, 0))

    for i, im in enumerate(frames):
        r = i // COLS
        c = i % COLS
        # Align bottom-center inside cell so feet match nicely
        ox = c * cell_w + (cell_w - im.width) // 2
        oy = r * cell_h + (cell_h - im.height)
        sheet.paste(im, (ox, oy), im)

    return sheet, cell_w, cell_h


def main() -> int:
    if not PETS_DIR.is_dir():
        print(f"ERROR: Pets dir not found: {PETS_DIR}", file=sys.stderr)
        return 1

    SPRITES_OUT.mkdir(parents=True, exist_ok=True)

    index = []
    climbing_ids = []
    skipped = 0
    shiny_packed = 0

    for entry in sorted(PETS_DIR.iterdir(), key=lambda p: p.name):
        if not entry.is_dir():
            continue
        cfg_path = entry / "config.json"
        if not cfg_path.exists():
            skipped += 1
            continue

        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        physics = cfg.get("physics", {})
        images = cfg.get("images", {})
        flying = bool(physics.get("is_flying", False))
        climbing = bool(physics.get("is_climbing", False)) and not flying

        normal_sheet, cell_w, cell_h = build_sheet(entry)
        if normal_sheet is None:
            skipped += 1
            continue

        pet_id = entry.name
        normal_sheet.save(SPRITES_OUT / f"{pet_id}.png", optimize=True)

        has_shiny = False
        shiny_dir = entry / "shiny"
        if shiny_dir.is_dir():
            shiny_sheet, _, _ = build_sheet(shiny_dir)
            if shiny_sheet is not None:
                shiny_sheet.save(SPRITES_OUT / f"{pet_id}_shiny.png", optimize=True)
                has_shiny = True
                shiny_packed += 1

        index.append({
            "id": pet_id,
            "name": cfg.get("display_name", pet_id.replace("_", " ").title()),
            "size": int(physics.get("size", 64)),
            "speed": float(physics.get("movement_speed", 2)),
            "flying": flying,
            "offsetY": int(physics.get("offset_y", 0)),
            "frameActive": int(images.get("frame_rate_active", 120)),
            "frameIdle": int(images.get("frame_rate_idle", 200)),
            "hasShiny": has_shiny,
            "cellW": cell_w,
            "cellH": cell_h,
        })
        if climbing:
            climbing_ids.append(pet_id)

    index.sort(key=lambda x: x["name"].lower())
    (ASSETS_DIR / "pets_index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (ASSETS_DIR / "climbing_pets.json").write_text(
        json.dumps(sorted(climbing_ids), separators=(",", ":")),
        encoding="utf-8",
    )

    total_bytes = sum(f.stat().st_size for f in SPRITES_OUT.glob("*.png"))
    print(f"Packed {len(index)} pets ({shiny_packed} shiny), skipped {skipped}, sprites={total_bytes/1024/1024:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
