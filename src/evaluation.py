def intersection_over_union(box_a: dict, box_b: dict) -> float:
    """Overlap of two boxes in pixel corners: intersection area divided by union area, from 0 to 1."""
    # The intersection is the rectangle between the inner edges of both boxes
    intersection_xmin = max(box_a["xmin"], box_b["xmin"])
    intersection_ymin = max(box_a["ymin"], box_b["ymin"])
    intersection_xmax = min(box_a["xmax"], box_b["xmax"])
    intersection_ymax = min(box_a["ymax"], box_b["ymax"])

    # max(0, ...) handles boxes that do not overlap: the "rectangle" would have a negative size
    intersection_width = max(0.0, intersection_xmax - intersection_xmin)
    intersection_height = max(0.0, intersection_ymax - intersection_ymin)
    intersection_area = intersection_width * intersection_height

    area_a = (box_a["xmax"] - box_a["xmin"]) * (box_a["ymax"] - box_a["ymin"])
    area_b = (box_b["xmax"] - box_b["xmin"]) * (box_b["ymax"] - box_b["ymin"])
    # The intersection is counted in both areas, so it is subtracted once
    union_area = area_a + area_b - intersection_area

    return intersection_area / union_area if union_area > 0 else 0.0

def match_predictions(
    ground_truth_boxes: list[dict],
    predicted_boxes: list[dict],
    confidence_threshold: float,
    iou_threshold: float = 0.5,
) -> dict[str, list]:
    """Match predictions to ground truth boxes of one image.

    Returns true positives (prediction, matched ground truth index, IoU),
    false positives (predictions without a match) and missed ground truth boxes.
    """
    kept_predictions = [
        prediction for prediction in predicted_boxes
        if prediction["confidence"] >= confidence_threshold
    ]
    # The most confident predictions get the first chance to claim a polyp, as in standard
    # detection metrics; a weaker duplicate of the same polyp then becomes a false positive
    kept_predictions.sort(key=lambda prediction: prediction["confidence"], reverse=True)

    matched_ground_truth_indices = set()
    true_positives = []
    false_positives = []

    for prediction in kept_predictions:
        best_iou = 0.0
        best_index = None
        for ground_truth_index, ground_truth_box in enumerate(ground_truth_boxes):
            # Each polyp can be matched only once
            if ground_truth_index in matched_ground_truth_indices:
                continue
            iou = intersection_over_union(prediction, ground_truth_box)
            if iou > best_iou:
                best_iou, best_index = iou, ground_truth_index

        if best_index is not None and best_iou >= iou_threshold:
            matched_ground_truth_indices.add(best_index)
            true_positives.append((prediction, best_index, best_iou))
        else:
            false_positives.append(prediction)

    missed = [
        ground_truth_box
        for ground_truth_index, ground_truth_box in enumerate(ground_truth_boxes)
        if ground_truth_index not in matched_ground_truth_indices
    ]
    return {"true_positives": true_positives, "false_positives": false_positives, "missed": missed}