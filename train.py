"""Train and evaluate a MobileNet transfer-learning classifier on the ArASL dataset."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import random
import time
from typing import Dict, List, Sequence, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

from letters import (
    discover_dataset_folders,
    format_class_label,
    list_class_images,
    verify_dataset_structure,
)

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


class ArASLDataset(Dataset):
    """PyTorch Dataset backed by explicit (image_path, class_index) samples."""

    def __init__(self, samples: Sequence[Tuple[Path, int]], transform: transforms.Compose) -> None:
        self.samples = list(samples)
        self.transform = transform

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        img_path, label = self.samples[idx]
        with Image.open(img_path) as img:
            rgb_img = img.convert("RGB")
        return self.transform(rgb_img), label


def set_seed(seed: int) -> None:
    """Make dataset sampling and training reproducible."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def build_stratified_splits(
    data_dir: Path,
    max_per_class: int,
    val_split: float,
    test_split: float,
    seed: int,
) -> Tuple[List[str], List[Tuple[Path, int]], List[Tuple[Path, int]], List[Tuple[Path, int]]]:
    """Scan ArASL folders, optionally cap samples per class, and split into train/val/test."""
    if val_split + test_split >= 0.9 or val_split <= 0 or test_split <= 0:
        raise ValueError("val_split and test_split must be > 0 and sum to < 0.9.")

    discovered = discover_dataset_folders(data_dir)
    if not discovered:
        raise FileNotFoundError(
            f"No valid ArASL class folders found in '{data_dir}'. "
            "Check that the dataset was extracted properly."
        )

    class_images_map: List[Tuple[str, List[Path]]] = []
    for class_name in sorted(discovered.keys()):
        images = list_class_images(discovered[class_name])
        if images:
            class_images_map.append((class_name, images))

    if not class_images_map:
        raise FileNotFoundError(
            f"Found ArASL folders in '{data_dir}', but none contain valid image files."
        )

    class_names = [name for name, _ in class_images_map]
    rng = random.Random(seed)

    train_samples: List[Tuple[Path, int]] = []
    val_samples: List[Tuple[Path, int]] = []
    test_samples: List[Tuple[Path, int]] = []

    for class_idx, (_, images) in enumerate(class_images_map):
        images = list(images)
        rng.shuffle(images)
        if max_per_class > 0 and len(images) > max_per_class:
            images = images[:max_per_class]

        n_total = len(images)
        if n_total >= 3:
            n_test = max(1, min(n_total - 2, int(round(n_total * test_split))))
            n_val = max(1, min(n_total - 1 - n_test, int(round(n_total * val_split))))
            test_imgs = images[:n_test]
            val_imgs = images[n_test : n_test + n_val]
            train_imgs = images[n_test + n_val :]
        else:
            test_imgs = []
            val_imgs = []
            train_imgs = images

        train_samples.extend((p, class_idx) for p in train_imgs)
        val_samples.extend((p, class_idx) for p in val_imgs)
        test_samples.extend((p, class_idx) for p in test_imgs)

    rng.shuffle(train_samples)
    rng.shuffle(val_samples)
    rng.shuffle(test_samples)
    return class_names, train_samples, val_samples, test_samples


def build_transforms(img_size: int) -> Tuple[transforms.Compose, transforms.Compose]:
    """Build train and evaluation transforms without horizontal flipping."""
    # Note: Do NOT apply RandomHorizontalFlip because mirroring hands swaps left/right
    # orientation and alters the meaning of Arabic Sign Language letters.
    train_tf = transforms.Compose(
        [
            transforms.Resize((img_size, img_size)),
            transforms.RandomRotation(degrees=12),
            transforms.RandomAffine(degrees=0, translate=(0.08, 0.08), scale=(0.9, 1.1)),
            transforms.ColorJitter(brightness=0.2, contrast=0.2),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )
    eval_tf = transforms.Compose(
        [
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )
    return train_tf, eval_tf


def create_mobilenet_model(num_classes: int, freeze_backbone: bool = False) -> nn.Module:
    """Create a MobileNetV2 transfer-learning classifier."""
    weights = models.MobileNet_V2_Weights.DEFAULT
    model = models.mobilenet_v2(weights=weights)

    if freeze_backbone:
        for param in model.features.parameters():
            param.requires_grad = False
    else:
        # Freeze early low-level layers and fine-tune higher semantic blocks + head.
        for idx, block in enumerate(model.features):
            requires_grad = idx >= 10
            for param in block.parameters():
                param.requires_grad = requires_grad

    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.3),
        nn.Linear(in_features, num_classes),
    )
    return model


@torch.no_grad()
def evaluate_loader(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
) -> Tuple[float, float, List[int], List[int]]:
    """Run evaluation over a DataLoader and return (loss, accuracy, y_true, y_pred)."""
    model.eval()
    total_loss = 0.0
    total_samples = 0
    all_targets: List[int] = []
    all_preds: List[int] = []

    for images, targets in loader:
        images = images.to(device)
        targets = targets.to(device)
        logits = model(images)
        loss = criterion(logits, targets)

        batch_size = targets.size(0)
        total_loss += loss.item() * batch_size
        total_samples += batch_size

        preds = logits.argmax(dim=1)
        all_targets.extend(targets.cpu().tolist())
        all_preds.extend(preds.cpu().tolist())

    avg_loss = total_loss / max(1, total_samples)
    acc = accuracy_score(all_targets, all_preds) if all_targets else 0.0
    return avg_loss, float(acc), all_targets, all_preds


def save_confusion_matrix_plot(
    cm: np.ndarray,
    class_names: Sequence[str],
    output_path: Path,
) -> None:
    """Save a readable confusion matrix figure for reports and the Streamlit sidebar."""
    fig_size = max(10, int(len(class_names) * 0.42))
    fig, ax = plt.subplots(figsize=(fig_size, fig_size))
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    ax.set(
        xticks=np.arange(len(class_names)),
        yticks=np.arange(len(class_names)),
        xticklabels=class_names,
        yticklabels=class_names,
        ylabel="True Class",
        xlabel="Predicted Class",
        title="ArASL MobileNetV2 Confusion Matrix (Test Set)",
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")

    thresh = cm.max() / 2.0 if cm.size > 0 else 0.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            if cm[i, j] > 0:
                ax.text(
                    j,
                    i,
                    format(cm[i, j], "d"),
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="white" if cm[i, j] > thresh else "black",
                )

    fig.tight_layout()
    fig.savefig(output_path, dpi=180)
    plt.close(fig)


def train(args: argparse.Namespace) -> None:
    """Execute dataset loading, MobileNetV2 training, evaluation, and artifact export."""
    set_seed(args.seed)
    data_dir = Path(args.data_dir)
    output_dir = Path(args.output_dir)

    summary = verify_dataset_structure(data_dir)
    print("=== ArASL Dataset Verification ===")
    print(f"Resolved root   : {summary['resolved_root']}")
    print(f"Found classes   : {summary['found_classes']} / {summary['expected_classes']}")
    print(f"Total images    : {summary['total_images']}")
    if summary["missing_classes"]:
        print(f"Missing classes : {', '.join(summary['missing_classes'])}")

    if args.check_data:
        for cls_name, count in sorted(summary["image_counts"].items()):
            ar_char, ar_name = format_class_label(cls_name)
            print(f"  - {cls_name:<8} ({ar_char} / {ar_name}): {count} images")
        return

    output_dir.mkdir(parents=True, exist_ok=True)
    class_names, train_samples, val_samples, test_samples = build_stratified_splits(
        data_dir=data_dir,
        max_per_class=args.max_per_class,
        val_split=args.val_split,
        test_split=args.test_split,
        seed=args.seed,
    )
    print(
        f"Split sizes -> Train: {len(train_samples)}, "
        f"Val: {len(val_samples)}, Test: {len(test_samples)}"
    )

    train_tf, eval_tf = build_transforms(args.img_size)
    train_loader = DataLoader(
        ArASLDataset(train_samples, train_tf),
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=args.num_workers,
    )
    val_loader = DataLoader(
        ArASLDataset(val_samples, eval_tf),
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers,
    )
    test_loader = DataLoader(
        ArASLDataset(test_samples, eval_tf),
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers,
    )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training device : {device}")

    model = create_mobilenet_model(
        num_classes=len(class_names),
        freeze_backbone=args.freeze_backbone,
    ).to(device)

    criterion = nn.CrossEntropyLoss()
    trainable_params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable_params, lr=args.lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1, args.epochs))

    best_val_acc = -1.0
    best_weights = copy.deepcopy(model.state_dict())
    history: List[Dict[str, float]] = []

    for epoch in range(1, args.epochs + 1):
        start_time = time.time()
        model.train()
        running_loss = 0.0
        running_correct = 0
        total_train = 0

        for images, targets in train_loader:
            images = images.to(device)
            targets = targets.to(device)

            optimizer.zero_grad()
            logits = model(images)
            loss = criterion(logits, targets)
            loss.backward()
            optimizer.step()

            batch_size = targets.size(0)
            running_loss += loss.item() * batch_size
            running_correct += (logits.argmax(dim=1) == targets).sum().item()
            total_train += batch_size

        scheduler.step()
        train_loss = running_loss / max(1, total_train)
        train_acc = running_correct / max(1, total_train)
        val_loss, val_acc, _, _ = evaluate_loader(model, val_loader, criterion, device)
        elapsed = time.time() - start_time

        history.append(
            {
                "epoch": epoch,
                "train_loss": round(train_loss, 4),
                "train_acc": round(train_acc, 4),
                "val_loss": round(val_loss, 4),
                "val_acc": round(val_acc, 4),
                "seconds": round(elapsed, 2),
            }
        )
        print(
            f"Epoch {epoch:02d}/{args.epochs:02d} | "
            f"Train Loss: {train_loss:.4f} Acc: {train_acc:.4f} | "
            f"Val Loss: {val_loss:.4f} Acc: {val_acc:.4f} | "
            f"{elapsed:.1f}s"
        )

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_weights = copy.deepcopy(model.state_dict())

    model.load_state_dict(best_weights)
    test_loss, test_acc, y_true, y_pred = evaluate_loader(model, test_loader, criterion, device)
    macro_f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))

    print("\n=== Final Test Evaluation ===")
    print(f"Best Val Accuracy : {best_val_acc:.4f}")
    print(f"Test Accuracy     : {test_acc:.4f}")
    print(f"Test Macro F1     : {macro_f1:.4f}")
    print(f"Test Loss         : {test_loss:.4f}")

    report_dict = classification_report(
        y_true,
        y_pred,
        labels=list(range(len(class_names))),
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(class_names))))

    cm_path = output_dir / "confusion_matrix.png"
    save_confusion_matrix_plot(cm, class_names, cm_path)

    class_to_arabic = {
        cls_name: {
            "char": format_class_label(cls_name)[0],
            "name": format_class_label(cls_name)[1],
        }
        for cls_name in class_names
    }

    checkpoint_path = output_dir / "arasl_mobilenetv2.pt"
    torch.save(
        {
            "arch": "mobilenet_v2",
            "img_size": args.img_size,
            "class_names": class_names,
            "class_to_arabic": class_to_arabic,
            "val_acc": float(best_val_acc),
            "test_acc": float(test_acc),
            "test_macro_f1": macro_f1,
            "model_state_dict": best_weights,
        },
        checkpoint_path,
    )

    metrics_path = output_dir / "metrics.json"
    with metrics_path.open("w", encoding="utf-8") as f:
        json.dump(
            {
                "arch": "mobilenet_v2",
                "img_size": args.img_size,
                "max_per_class": args.max_per_class,
                "num_classes": len(class_names),
                "class_names": class_names,
                "train_size": len(train_samples),
                "val_size": len(val_samples),
                "test_size": len(test_samples),
                "best_val_acc": round(float(best_val_acc), 4),
                "test_acc": round(float(test_acc), 4),
                "test_macro_f1": round(macro_f1, 4),
                "test_loss": round(float(test_loss), 4),
                "history": history,
                "classification_report": report_dict,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    print(f"Saved model checkpoint : {checkpoint_path}")
    print(f"Saved metrics report   : {metrics_path}")
    print(f"Saved confusion matrix : {cm_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train MobileNetV2 on the Arabic Sign Language (ArASL) dataset."
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data/ArASL",
        help="Path to the extracted ArASL dataset folder (containing the 32 class directories).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="artifacts",
        help="Directory where model checkpoint, metrics.json, and confusion_matrix.png are saved.",
    )
    parser.add_argument(
        "--max-per-class",
        type=int,
        default=500,
        help="Max images per class (e.g. 500 for fast training; 0 to use all ~54k images).",
    )
    parser.add_argument("--epochs", type=int, default=8, help="Number of training epochs.")
    parser.add_argument("--batch-size", type=int, default=32, help="Mini-batch size.")
    parser.add_argument("--lr", type=float, default=3e-4, help="Initial AdamW learning rate.")
    parser.add_argument("--img-size", type=int, default=224, help="Input resolution for MobileNetV2.")
    parser.add_argument("--val-split", type=float, default=0.15, help="Validation split fraction.")
    parser.add_argument("--test-split", type=float, default=0.15, help="Test split fraction.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument(
        "--num-workers",
        type=int,
        default=0,
        help="PyTorch DataLoader workers (0 is safest on Windows).",
    )
    parser.add_argument(
        "--freeze-backbone",
        action="store_true",
        help="Freeze all MobileNetV2 feature layers and train only the linear classifier head.",
    )
    parser.add_argument(
        "--check-data",
        action="store_true",
        help="Only verify dataset folder names and image counts without training.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    train(parse_args())
