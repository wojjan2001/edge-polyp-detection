"""Prepare the Kvasir-SEG dataset in YOLO format, using the committed train/val/test split.

Run from the repository root:
    python -m scripts.prepare_dataset
"""
import argparse
import shutil

from pathlib import Path
from src.kvasir_seg import load_bboxes
from src.splits import load_splits
from src.yolo_format import export_split, write_dataset_yaml


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--data-dir", type=Path, default=Path("data/kvasir-seg"),
        help="Extracted Kvasir-SEG folder (with images/ and kavsir_bboxes.json)",
    )
    parser.add_argument(
        "--splits-dir", type=Path, default=Path("splits"),
        help="Folder with train.txt, val.txt and test.txt",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path("data/yolo"),
        help="Output folder for YOLO images and labels (deleted and recreated)",
    )
    return parser.parse_args()

def main(args: argparse.Namespace) -> None:
    bboxes = load_bboxes(args.data_dir)
    splits = load_splits(args.splits_dir)

    # Fail early with a clear message instead of a KeyError deep inside the export,
    # e.g. when split files and the downloaded dataset version do not match
    split_ids = [image_id for ids in splits.values() for image_id in ids]
    missing_ids = [image_id for image_id in split_ids if image_id not in bboxes]
    if missing_ids:
        raise SystemExit(f"{len(missing_ids)} split ids not found in annotations, e.g. {missing_ids[:3]}")

    # Start from a clean folder, so files from earlier runs cannot leak into the dataset
    if args.output_dir.exists():
        shutil.rmtree(args.output_dir)

    total_counts = {"images": 0, "boxes": 0, "masked": 0}
    for split_name, image_ids in splits.items():
        counts = export_split(split_name, image_ids, bboxes, args.data_dir, args.output_dir)
        print(f"{split_name:>5}: {counts}")
        for count_name, value in counts.items():
            total_counts[count_name] += value
    print(f"total: {total_counts}")
    
    yaml_path = write_dataset_yaml(args.output_dir)
    print(f"Dataset config written to {yaml_path}")

if __name__ == "__main__":
    main(parse_args())