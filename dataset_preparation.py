"""
dataset_preparation.py
======================
Downloads 45 images from the Microsoft COCO 2017 validation set that contain
'car' or 'person' annotations and saves them together with a ground-truth
annotations file in COCO JSON format under dataset/coco/.

Usage
-----
    python dataset_preparation.py

After running this script:
  - dataset/coco/images/  – contains the 45 downloaded JPEG files
  - dataset/coco/annotations.json – COCO-format ground-truth for those images

BDD100K
-------
Register at https://bdd-data.berkeley.edu/ and place 45 BDD100K images (with
cars / persons) inside dataset/bdd100k/images/.  Save their annotations in
dataset/bdd100k/labels.json using the same COCO-format schema as above.

Captured images
---------------
Place your own images inside dataset/captured/images/ and annotate them in
dataset/captured/labels.json (COCO-format).
"""

import json
import os
import urllib.request
from pathlib import Path

# ── constants ────────────────────────────────────────────────────────────────
ANNOTATIONS_URL = (
    "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"
)
NUM_COCO_IMAGES = 45          # number of COCO images to download
TARGET_CATEGORIES = {"car", "person"}  # COCO category names to focus on

BASE_DIR = Path(__file__).parent
COCO_DIR = BASE_DIR / "dataset" / "coco"
IMAGE_DIR = COCO_DIR / "images"
ANNOT_ZIP = COCO_DIR / "annotations_trainval2017.zip"
ANNOT_FILE = COCO_DIR / "raw_annotations" / "instances_val2017.json"
OUTPUT_ANNOT = COCO_DIR / "annotations.json"


# ── helpers ──────────────────────────────────────────────────────────────────

def _reporthook(count, block_size, total_size):
    """Simple download progress bar."""
    pct = int(count * block_size * 100 / total_size) if total_size > 0 else 0
    pct = min(pct, 100)
    print(f"\r  {pct:3d}%", end="", flush=True)


def download_file(url: str, dest: Path) -> None:
    """Download *url* to *dest* with a progress indicator."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        print(f"  Already exists: {dest.name}")
        return
    print(f"Downloading {url} …")
    urllib.request.urlretrieve(url, dest, reporthook=_reporthook)
    print()


def download_annotations() -> dict:
    """Download & unzip COCO 2017 val annotations; return the parsed JSON."""
    import zipfile

    download_file(ANNOTATIONS_URL, ANNOT_ZIP)

    raw_dir = COCO_DIR / "raw_annotations"
    raw_dir.mkdir(parents=True, exist_ok=True)

    if not ANNOT_FILE.exists():
        print("Extracting annotations …")
        with zipfile.ZipFile(ANNOT_ZIP, "r") as zf:
            # Only extract the validation instance file to save space
            for member in zf.namelist():
                if "instances_val2017" in member:
                    zf.extract(member, raw_dir)
            # The zip puts files inside an "annotations/" sub-folder
            extracted = raw_dir / "annotations" / "instances_val2017.json"
            if extracted.exists() and not ANNOT_FILE.exists():
                extracted.rename(ANNOT_FILE)

    print(f"Loading annotations from {ANNOT_FILE} …")
    with open(ANNOT_FILE) as f:
        return json.load(f)


def select_images(coco_data: dict, n: int) -> tuple[list, list, list]:
    """
    Select *n* COCO val images that contain at least one car or person.

    Returns
    -------
    selected_images : list of COCO image dicts
    selected_annots : list of COCO annotation dicts for those images
    target_cat_ids  : list of category IDs for the target categories
    """
    # Build category id → name map
    cat_id_to_name = {c["id"]: c["name"] for c in coco_data["categories"]}
    target_cat_ids = [
        cid for cid, name in cat_id_to_name.items() if name in TARGET_CATEGORIES
    ]

    # Collect image ids that have at least one target annotation
    image_ids_with_targets: set[int] = set()
    for ann in coco_data["annotations"]:
        if ann["category_id"] in target_cat_ids:
            image_ids_with_targets.add(ann["image_id"])

    # Select the first *n* such images
    selected_image_ids = list(image_ids_with_targets)[:n]

    selected_images = [
        img for img in coco_data["images"] if img["id"] in selected_image_ids
    ]
    selected_annots = [
        ann
        for ann in coco_data["annotations"]
        if ann["image_id"] in selected_image_ids
        and ann["category_id"] in target_cat_ids
    ]

    return selected_images, selected_annots, target_cat_ids


def download_images(images: list) -> None:
    """Download each COCO val image to IMAGE_DIR."""
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    base_url = "http://images.cocodataset.org/val2017/"
    for i, img in enumerate(images, 1):
        dest = IMAGE_DIR / img["file_name"]
        if dest.exists():
            print(f"  [{i:02d}/{len(images)}] Already exists: {img['file_name']}")
            continue
        url = base_url + img["file_name"]
        print(f"  [{i:02d}/{len(images)}] Downloading {img['file_name']} …")
        try:
            urllib.request.urlretrieve(url, dest)
        except Exception as exc:  # noqa: BLE001
            print(f"    Warning: failed to download {url}: {exc}")


def save_annotations(
    images: list,
    annots: list,
    target_cat_ids: list,
    coco_data: dict,
) -> None:
    """Save a minimal COCO-format annotations JSON for the selected images."""
    # Keep only target categories
    categories = [
        c for c in coco_data["categories"] if c["id"] in target_cat_ids
    ]
    subset = {
        "info": {"description": "COCO 2017 val subset – cars & persons"},
        "images": images,
        "annotations": annots,
        "categories": categories,
    }
    OUTPUT_ANNOT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_ANNOT, "w") as f:
        json.dump(subset, f, indent=2)
    print(f"Saved {len(images)} image records and {len(annots)} annotations → {OUTPUT_ANNOT}")


# ── BDD100K placeholder ───────────────────────────────────────────────────────

def create_bdd100k_placeholder() -> None:
    """
    Print instructions for the BDD100K portion of the dataset.
    A placeholder labels.json (empty annotations) is created so the notebook
    can detect the presence of the BDD100K directory.
    """
    bdd_dir = BASE_DIR / "dataset" / "bdd100k" / "images"
    bdd_dir.mkdir(parents=True, exist_ok=True)
    placeholder = BASE_DIR / "dataset" / "bdd100k" / "labels.json"
    if not placeholder.exists():
        # Minimal valid COCO-format stub
        stub = {
            "info": {"description": "BDD100K subset – cars & persons (add your images here)"},
            "images": [],
            "annotations": [],
            "categories": [
                {"id": 1, "name": "person"},
                {"id": 3, "name": "car"},
            ],
        }
        with open(placeholder, "w") as f:
            json.dump(stub, f, indent=2)
    print(
        "\nBDD100K instructions\n"
        "────────────────────\n"
        "1. Register at https://bdd-data.berkeley.edu/\n"
        "2. Download 45 images that contain cars / persons.\n"
        f"3. Place them in: {bdd_dir}\n"
        f"4. Add their COCO-format annotations to: {placeholder}\n"
    )


# ── captured images placeholder ───────────────────────────────────────────────

def create_captured_placeholder() -> None:
    """Create stub annotations for the 10 custom captured images."""
    cap_dir = BASE_DIR / "dataset" / "captured" / "images"
    cap_dir.mkdir(parents=True, exist_ok=True)
    placeholder = BASE_DIR / "dataset" / "captured" / "labels.json"
    if not placeholder.exists():
        stub = {
            "info": {"description": "Custom captured images – cars & persons"},
            "images": [],
            "annotations": [],
            "categories": [
                {"id": 1, "name": "person"},
                {"id": 3, "name": "car"},
            ],
        }
        with open(placeholder, "w") as f:
            json.dump(stub, f, indent=2)
    print(
        "\nCaptured images instructions\n"
        "─────────────────────────────\n"
        "1. Place your 10 captured images inside:\n"
        f"   {cap_dir}\n"
        f"2. Add COCO-format annotations to: {placeholder}\n"
    )


# ── entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    print("=" * 60)
    print("Dataset Preparation – COCO 2017 val subset")
    print("=" * 60)

    # Download and parse COCO 2017 val annotations
    coco_data = download_annotations()

    # Select 45 images with cars / persons
    images, annots, target_cat_ids = select_images(coco_data, NUM_COCO_IMAGES)
    print(
        f"\nSelected {len(images)} images with {len(annots)} annotations "
        f"(categories: {TARGET_CATEGORIES})"
    )

    # Download those images
    print("\nDownloading COCO images …")
    download_images(images)

    # Save subset annotations
    save_annotations(images, annots, target_cat_ids, coco_data)

    # Create placeholders for BDD100K and captured images
    create_bdd100k_placeholder()
    create_captured_placeholder()

    print("\n✓ Dataset preparation complete.")
    print("  Run `jupyter notebook object_detection_system.ipynb` to proceed.")


if __name__ == "__main__":
    main()
