# Object Detection System – Aminu Musa Ambursa (750089091)

A YOLOv8-based object detection system that detects **cars** and **pedestrians**
in images drawn from three different sources:

| Source | Count | Category |
|---|---|---|
| Microsoft COCO 2017 (val) | 45 | Cars & Persons |
| BDD100K | 45 | Cars & Persons |
| Custom captured images | 10 | Cars & Persons |
| **Total** | **100** | — |

## Repository Structure

```
CV/
├── object_detection_system.ipynb   # Main notebook – run this
├── dataset_preparation.py          # Helper: download COCO test images
├── requirements.txt                # Python dependencies
├── README.md                       # This file
└── dataset/
    ├── coco/                       # 45 images from MS COCO 2017 val
    ├── bdd100k/                    # 45 images from BDD100K
    └── captured/                   # 10 custom captured images
```

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Prepare the dataset

```bash
python dataset_preparation.py
```

This script automatically downloads 45 COCO 2017 validation images (cars &
pedestrians) together with their ground-truth annotations.

For **BDD100K**, register at <https://bdd-data.berkeley.edu/> and place 45
images (with cars / persons) inside `dataset/bdd100k/`.  BDD100K JSON
annotations for those images should be saved as `dataset/bdd100k/labels.json`.

Place your own **captured images** inside `dataset/captured/` and add their
annotations to `dataset/captured/labels.json` following the same COCO-style
format (see the notebook for the schema).

### 3. Run the notebook

```bash
jupyter notebook object_detection_system.ipynb
```

Execute all cells from top to bottom.  The notebook will:

* Load the pre-trained **YOLOv8n** model.
* Run inference on all 100 test images.
* Compute **Precision**, **Recall**, **F1**, **mAP@0.5** and **mAP@0.5:0.95**.
* Display qualitative examples (successful detection and failure case).
* Save all prediction images to `results/`.

## Evaluation Metrics

| Metric | Description |
|---|---|
| Precision | TP / (TP + FP) – fraction of detections that are correct |
| Recall | TP / (TP + FN) – fraction of ground-truth objects detected |
| F1 | Harmonic mean of Precision and Recall |
| mAP@0.5 | Mean Average Precision at IoU threshold 0.50 |
| mAP@0.5:0.95 | Mean Average Precision averaged over IoU 0.50–0.95 (COCO standard) |

## Requirements

* Python ≥ 3.9
* CUDA GPU (optional – CPU inference is supported but slower)
