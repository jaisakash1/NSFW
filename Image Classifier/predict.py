"""
Dense Sliding-Window Predictor for WMIL Nude Detector
======================================================
Replaces the paper's 11/16 fixed crops with a dense sliding window
that scans the image at the scale the model was trained on.

WHY fixed crops fail on high-res images
----------------------------------------
Training (DS3, ~460px wide): crops are 2-3× annotation size → nude
fills ~11-25% of each 224×224 crop. That is what the model learned.

Inference (DS1, 2000-8000px): after 690px normalization, fixed crops
at 1/2 or 2/3 scale present nude content at <1% of crop area.
Model has never seen nude that small → misses it.

The fix: slide windows of 200-330px on the 690px-normalized image,
which matches the same relative scale as the training distribution.
Max-pool the scores (if ANY window fires → positive).

Usage
------
  # Single image
  python predict_dense.py --checkpoint checkpoints/best.pt --image path/to/image.jpg

  # Directory
  python predict_dense.py --checkpoint checkpoints/best.pt --dir path/to/folder

  # Robustness test with dense mode
  python -u tests/test_robustness.py --checkpoint checkpoints/best.pt --inference-mode dense --n 100
"""

import os
import sys
import argparse
from pathlib import Path

import torch
import torch.nn as nn
import torchvision
import torchvision.transforms as T
from torchvision.models import MobileNet_V2_Weights
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
INPUT_SIZE      = 224
THRESHOLD       = 0.5
NORM_SHORT      = 690      # normalise shorter side before sliding
BATCH_SIZE      = 64       # patches per forward pass (RTX 3060 12GB fits 64 easily)

# Window sizes on the NORM_SHORT-normalised image.
# Derived from training distribution:
#   DS3 images ~460px → training crops 134-200px → rescaled to 690px → 200-300px
# Three scales gives coarse/medium/fine coverage.
WINDOW_SIZES  = [200, 265, 330]
STRIDE_RATIO  = 0.5        # 50% overlap between windows

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD  = [0.229, 0.224, 0.225]

_eval_tf = None
def get_eval_tf():
    global _eval_tf
    if _eval_tf is None:
        _eval_tf = T.Compose([
            T.Resize((INPUT_SIZE, INPUT_SIZE)),
            T.ToTensor(),
            T.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ])
    return _eval_tf


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
class MobileNetMIL(nn.Module):
    def __init__(self):
        super().__init__()
        self.backbone = torchvision.models.mobilenet_v2(
            weights=MobileNet_V2_Weights.IMAGENET1K_V1
        )
        in_f = self.backbone.classifier[1].in_features
        self.backbone.classifier[1] = nn.Linear(in_f, 1)

    def forward_regions(self, regions: torch.Tensor) -> torch.Tensor:
        return self.backbone(regions).squeeze(-1)


class Config:
    """Stub so pickle can deserialise Config saved in checkpoints."""
    pass


def load_model(ckpt_path: str, device: torch.device) -> MobileNetMIL:
    model = MobileNetMIL().to(device)
    ckpt  = torch.load(ckpt_path, map_location=device, weights_only=False)
    state = ckpt.get('model_state', ckpt)
    model.load_state_dict(state)
    model.eval()
    return model


# ---------------------------------------------------------------------------
# Sliding window
# ---------------------------------------------------------------------------
def resize_keep_aspect(img: Image.Image, short_side: int) -> Image.Image:
    w, h = img.size
    if min(w, h) <= short_side:
        return img
    if w < h:
        return img.resize((short_side, int(h * short_side / w)), Image.BILINEAR)
    else:
        return img.resize((int(w * short_side / h), short_side), Image.BILINEAR)


def extract_dense_windows(
    img: Image.Image,
    window_sizes: list = WINDOW_SIZES,
    stride_ratio: float = STRIDE_RATIO,
) -> torch.Tensor:
    """
    Returns a tensor of shape (N, 3, 224, 224) containing all sliding-window
    patches plus the 11 standard crops from the paper (for coverage at large scale).
    """
    img = resize_keep_aspect(img, NORM_SHORT)
    W, H  = img.size
    tf    = get_eval_tf()
    patches = []

    # --- Dense sliding windows ---
    for win in window_sizes:
        if win > W or win > H:
            continue
        stride = max(1, int(win * stride_ratio))
        y = 0
        while y + win <= H:
            x = 0
            while x + win <= W:
                patches.append(tf(img.crop((x, y, x + win, y + win))))
                x += stride
            # ensure we always include the right edge
            if x - stride + win < W:
                patches.append(tf(img.crop((W - win, y, W, y + win))))
            y += stride
        # ensure we always include the bottom edge
        if y - stride + win < H:
            x = 0
            while x + win <= W:
                patches.append(tf(img.crop((x, H - win, x + win, H))))
                x += stride
            if x - stride + win < W:
                patches.append(tf(img.crop((W - win, H - win, W, H))))

    # --- Standard crops (paper's 11 crops) for large-scale coverage ---
    for scale in [0.5, 2.0 / 3.0]:
        sw = max(int(W * scale), 10)
        sh = max(int(H * scale), 10)
        cx = (W - sw) // 2
        cy = (H - sh) // 2
        for px, py in [(0, 0), (W - sw, 0), (0, H - sh), (W - sw, H - sh), (cx, cy)]:
            px = max(0, min(px, W - sw))
            py = max(0, min(py, H - sh))
            patches.append(tf(img.crop((px, py, px + sw, py + sh))))
    patches.append(tf(img))   # full image

    return torch.stack(patches)   # (N, 3, 224, 224)


@torch.no_grad()
def predict_dense(
    model: MobileNetMIL,
    img: Image.Image,
    device: torch.device,
    threshold: float = THRESHOLD,
    window_sizes: list = WINDOW_SIZES,
    stride_ratio: float = STRIDE_RATIO,
) -> tuple:
    """
    Dense sliding-window prediction.
    Returns (pred: int, max_prob: float, n_patches: int).
    """
    patches = extract_dense_windows(img, window_sizes, stride_ratio).to(device)

    all_probs = []
    for i in range(0, len(patches), BATCH_SIZE):
        batch = patches[i : i + BATCH_SIZE]
        with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
            logits = model.forward_regions(batch)
        all_probs.append(torch.sigmoid(logits))

    probs = torch.cat(all_probs)
    max_p = probs.max().item()
    return int(max_p > threshold), max_p, len(patches)


# ---------------------------------------------------------------------------
# Standalone CLI
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description='Dense sliding-window nude detector')
    parser.add_argument('--checkpoint', required=True, help='Path to .pt checkpoint')
    parser.add_argument('--image', default=None, help='Single image to predict')
    parser.add_argument('--dir',   default=None, help='Directory of images to predict')
    parser.add_argument('--threshold', type=float, default=THRESHOLD)
    parser.add_argument('--windows', nargs='+', type=int, default=WINDOW_SIZES,
                        help='Window sizes in pixels (on 690px-normalised image)')
    parser.add_argument('--stride', type=float, default=STRIDE_RATIO,
                        help='Stride as fraction of window size (default 0.5)')
    args = parser.parse_args()

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Device     : {device}")
    print(f"Checkpoint : {args.checkpoint}")
    print(f"Windows    : {args.windows}px  stride={args.stride}")
    print(f"Threshold  : {args.threshold}\n")

    model = load_model(args.checkpoint, device)

    exts = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}

    if args.image:
        paths = [args.image]
    elif args.dir:
        paths = [os.path.join(args.dir, f) for f in os.listdir(args.dir)
                 if os.path.splitext(f)[1].lower() in exts]
        paths.sort()
    else:
        parser.error('Provide --image or --dir')

    n_pos = n_neg = 0
    for path in paths:
        try:
            img = Image.open(path).convert('RGB')
            pred, score, n_patches = predict_dense(
                model, img, device, args.threshold, args.windows, args.stride
            )
            label = 'NUDE    ' if pred == 1 else 'non-nude'
            print(f"  [{label}]  score={score:.3f}  patches={n_patches:>4}  {os.path.basename(path)}")
            if pred == 1: n_pos += 1
            else: n_neg += 1
        except Exception as e:
            print(f"  [ERROR] {path}: {e}")

    if len(paths) > 1:
        print(f"\n  Total: {n_pos} nude / {n_neg} non-nude / {len(paths)} images")


if __name__ == '__main__':
    main()
