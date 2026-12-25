"""Rebuild checked-in responsive images with Pillow (optional authoring dependency)."""
import json
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images"
ORIGINALS = {
    "portrait": "assets/images/shafi-fy27-cutout.png",
    "mmf-gait": "Research-and-Collaboration/MMF-Gait.png",
    "mam-app": "Research-and-Collaboration/Mam-App.png",
    "yolip": "Research-and-Collaboration/YOLIP.png",
    "debris": "Research-and-Collaboration/Debris.png",
    "ait-talk": "photos/AIT-Thailand-August-22.jpg",
    "brur-talk": "photos/Talk_BRUR_Oct7-2025.jpg",
    "icatis-talk": "photos/iCST.jpg",
    "workshop-evidence": "assets/images/workshop-evidence.jpg",
    "workshop-cybercrime": "assets/images/workshop-cybercrime.jpg",
    "workshop-deepfakes": "assets/images/workshop-deepfakes.jpg",
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for key, original in ORIGINALS.items():
        with Image.open(ROOT / original) as opened:
            image = ImageOps.exif_transpose(opened)
            has_alpha = "A" in image.getbands() or "transparency" in image.info
            image = image.convert("RGBA" if has_alpha else "RGB")
        width, height = image.size
        sources = []
        basename = Path(original).stem if key == "portrait" else key
        for target_width in sorted({min(width, size) for size in (480, 960)}):
            target = OUT / f"{basename}-{target_width}.webp"
            resized = image.resize(
                (target_width, round(height * target_width / width)),
                Image.Resampling.LANCZOS,
            )
            # Preserve lettering in the authors' figures. Originals remain linked at full size.
            quality = 90 if original.startswith("Research-and-Collaboration/") else 82
            resized.save(target, "WEBP", quality=quality, method=6)
            sources.append({"src": target.relative_to(ROOT).as_posix(), "width": target_width})
        manifest[key] = {"fallback": original, "width": width, "height": height, "sources": sources}
    (OUT / "index.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
