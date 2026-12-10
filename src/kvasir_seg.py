import json
from pathlib import Path

# Annotation errors in Kvasir-SEG show up as lines or single clicks;
# no real polyp in a ~600 px image has a side this small.
MIN_BOX_SIDE_PX = 5


def load_bboxes(data_dir: Path) -> dict:
    with open(data_dir / "kavsir_bboxes.json") as bboxes_file:
        return json.load(bboxes_file)


def is_degenerate(box: dict) -> bool:
    box_width_px = box["xmax"] - box["xmin"]
    box_height_px = box["ymax"] - box["ymin"]
    return box_width_px < MIN_BOX_SIDE_PX or box_height_px < MIN_BOX_SIDE_PX


def valid_boxes(entry: dict) -> list[dict]:
    return [box for box in entry["bbox"] if not is_degenerate(box)]