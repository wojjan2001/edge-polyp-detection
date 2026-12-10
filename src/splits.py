from sklearn.model_selection import train_test_split
from pathlib import Path

RANDOM_SEED = 42


def make_splits(
    image_ids: set[str],
    sessile_ids: set[str],
    val_count: int,
    test_count: int,
) -> dict[str, list[str]]:
    # Sets have no guaranteed order; sorting makes the split reproducible across runs
    sorted_ids = sorted(image_ids)
    is_sessile = [image_id in sessile_ids for image_id in sorted_ids]

    remaining_ids, test_ids, remaining_is_sessile, _ = train_test_split(
        sorted_ids, is_sessile,
        test_size=test_count, stratify=is_sessile, random_state=RANDOM_SEED,
    )
    train_ids, val_ids = train_test_split(
        remaining_ids,
        test_size=val_count, stratify=remaining_is_sessile, random_state=RANDOM_SEED,
    )
    return {"train": sorted(train_ids), "val": sorted(val_ids), "test": sorted(test_ids)}

def save_splits(splits: dict[str, list[str]], splits_dir: Path) -> None:
    splits_dir.mkdir(parents=True, exist_ok=True)
    for split_name, split_ids in splits.items():
        (splits_dir / f"{split_name}.txt").write_text("\n".join(split_ids) + "\n")


def load_splits(splits_dir: Path) -> dict[str, list[str]]:
    return {
        split_path.stem: split_path.read_text().split()
        for split_path in sorted(splits_dir.glob("*.txt"))
    }