import shutil
from pathlib import Path

from PIL import Image

from src.kvasir_seg import valid_boxes
from src.preprocessing import find_scope_guide, mask_region

POLYP_CLASS_ID = 0
CLASS_NAMES = {POLYP_CLASS_ID: "polyp"}


def to_yolo_line(box: dict, image_width_px: int, image_height_px: int) -> str:
    x_center = (box["xmin"] + box["xmax"]) / 2 / image_width_px
    y_center = (box["ymin"] + box["ymax"]) / 2 / image_height_px
    width = (box["xmax"] - box["xmin"]) / image_width_px
    height = (box["ymax"] - box["ymin"]) / image_height_px
    return f"{POLYP_CLASS_ID} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}"


# Quality used only for re-saved (masked) images. Untouched images are copied byte for byte,
# because every JPEG re-save loses detail.
MASKED_JPEG_QUALITY = 95


def export_split(
    split_name: str,
    image_ids: list[str],
    bboxes: dict,
    source_dir: Path,
    output_dir: Path,
) -> dict[str, int]:
    """Write images and YOLO label files for one split. Return counts for sanity checks."""
    # YOLO expects images/<split> and labels/<split> side by side and matches files by name
    images_out_dir = output_dir / "images" / split_name
    labels_out_dir = output_dir / "labels" / split_name
    images_out_dir.mkdir(parents=True, exist_ok=True)
    labels_out_dir.mkdir(parents=True, exist_ok=True)

    counts = {"images": 0, "boxes": 0, "masked": 0}
    for image_id in image_ids:
        entry = bboxes[image_id]
        source_path = source_dir / "images" / f"{image_id}.jpg"
        target_path = images_out_dir / f"{image_id}.jpg"

        with Image.open(source_path) as image:
            scope_guide_region = find_scope_guide(image)
            if scope_guide_region is None:
                shutil.copy2(source_path, target_path)
            else:
                mask_region(image, scope_guide_region).save(target_path, quality=MASKED_JPEG_QUALITY)
                counts["masked"] += 1

        # Degenerate boxes are dropped here, so they never reach training or evaluation
        yolo_lines = [
            to_yolo_line(box, entry["width"], entry["height"])
            for box in valid_boxes(entry)
        ]
        (labels_out_dir / f"{image_id}.txt").write_text("\n".join(yolo_lines) + "\n")

        counts["images"] += 1
        counts["boxes"] += len(yolo_lines)
    return counts

def write_dataset_yaml(output_dir: Path) -> Path:
    """Write the YOLO dataset config next to the exported data and return its path."""
    # An absolute path avoids Ultralytics resolving a relative one against its own
    # datasets folder, which differs between the laptop and Colab
    dataset_root = output_dir.resolve().as_posix()
    class_lines = "\n".join(f"  {class_id}: {name}" for class_id, name in CLASS_NAMES.items())

    yaml_path = output_dir / "dataset.yaml"
    yaml_path.write_text(
        f"path: {dataset_root}\n"
        "train: images/train\n"
        "val: images/val\n"
        "test: images/test\n"
        f"names:\n{class_lines}\n"
    )
    return yaml_path