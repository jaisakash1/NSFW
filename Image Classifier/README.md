# Nude Image Detector

Binary classifier: **nude** vs **non-nude**.

---

## Setup (do this once)

### 1. Install Python 3.9+
Download from https://www.python.org/downloads/ if you don't have it.

### 2. Install PyTorch
Go to https://pytorch.org/get-started/locally/ and pick your setup.

**If you have an NVIDIA GPU (recommended):**
```
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

**If you only have CPU:**
```
pip install torch torchvision
```

### 3. Install remaining dependencies
```
pip install Pillow
```

---

## Usage

### Predict a single image
```
python predict.py --checkpoint checkpoints/best.pt --image path/to/photo.jpg
```

### Predict all images in a folder
```
python predict.py --checkpoint checkpoints/best.pt --dir path/to/folder/
```

### Example output
```
  [NUDE    ]  score=0.923  patches=312  photo.jpg
  [non-nude]  score=0.041  patches=295  landscape.jpg

  Total: 1 nude / 1 non-nude / 2 images
```

- `NUDE` = model detected nudity
- `non-nude` = model did not detect nudity
- `score` = confidence (0.0 to 1.0) — higher means more confident it's nude
- `patches` = number of image regions evaluated internally

---

## Adjusting sensitivity

By default the threshold is **0.5**. You can change it:

**More sensitive** (catches more nudity, more false alarms):
```
python predict.py --checkpoint checkpoints/best.pt --image photo.jpg --threshold 0.35
```

**More strict** (fewer false alarms, misses more nudity):
```
python predict.py --checkpoint checkpoints/best.pt --image photo.jpg --threshold 0.65
```

---

## Supported image formats

JPEG, PNG, BMP, WebP. Any resolution.

---

## Performance

| Metric | Value |
|---|---|
| AUC (internal val) | 0.987 |
| Recall @ 0.5 threshold | 91.6% |
| Specificity @ 0.5 threshold | 99.4% |

On images from a different source than training, recall drops to ~46% at threshold 0.5.
Lowering threshold to 0.35 recovers recall at the cost of more false positives.

---

## Known limitations

- High-resolution images (>2000px) may have lower recall. The model works best on images where the subject fills a reasonable portion of the frame.
- Artistic/medical nudity, anime, cartoons, or heavily cropped images may not behave as expected.
- The score is not a calibrated probability — treat it as a ranking score, not a percentage.

---

## Hardware

- CPU works but is slow (~3–5 sec/image).
- NVIDIA GPU (4GB+ VRAM) recommended (~50–200 ms/image).
