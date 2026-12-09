"""Arabic text normalization and ArASL (32-class) dataset mapping utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import random
import re
from typing import Dict, List, Optional, Sequence, Tuple

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# Arabic diacritics (tashkeel), Quranic annotation marks, and tatweel.
_ARABIC_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
_TATWEEL_RE = re.compile(r"\u0640+")
_MULTI_SPACE_RE = re.compile(r"\s+")


@dataclass(frozen=True)
class ArASLClassSpec:
    """Metadata for a single class in the 32-class ArASL dataset."""

    canonical_folder: str
    arabic_char: str
    arabic_name: str
    folder_aliases: Tuple[str, ...]


# Official 32 classes of the ArASL / ArSL2018 dataset (54,049 images).
ARASL_CLASSES: Tuple[ArASLClassSpec, ...] = (
    ArASLClassSpec("aleff", "ا", "ألف", ("aleff", "alef", "alif", "ا", "أ")),
    ArASLClassSpec("bb", "ب", "باء", ("bb", "ba", "baa", "ب")),
    ArASLClassSpec("taa", "ت", "تاء", ("taa", "ت")),
    ArASLClassSpec("thaa", "ث", "ثاء", ("thaa", "tha", "ث")),
    ArASLClassSpec("jeem", "ج", "جيم", ("jeem", "jim", "ج")),
    ArASLClassSpec("haa", "ح", "حاء", ("haa", "htaa", "ح")),
    ArASLClassSpec("khaa", "خ", "خاء", ("khaa", "kha", "khaw", "خ")),
    ArASLClassSpec("dal", "د", "دال", ("dal", "د")),
    ArASLClassSpec("thal", "ذ", "ذال", ("thal", "dhal", "ذ")),
    ArASLClassSpec("ra", "ر", "راء", ("ra", "raa", "ر")),
    ArASLClassSpec("zay", "ز", "زاي", ("zay", "zayn", "ز")),
    ArASLClassSpec("seen", "س", "سين", ("seen", "sin", "س")),
    ArASLClassSpec("sheen", "ش", "شين", ("sheen", "shin", "ش")),
    ArASLClassSpec("saad", "ص", "صاد", ("saad", "sad", "ص")),
    ArASLClassSpec("dhad", "ض", "ضاد", ("dhad", "dad", "ض")),
    ArASLClassSpec("ta", "ط", "طاء", ("ta", "taa_emphatic", "ط")),
    ArASLClassSpec("dha", "ظ", "ظاء", ("dha", "dhaa", "za", "ظ")),
    ArASLClassSpec("ain", "ع", "عين", ("ain", "ayn", "ع")),
    ArASLClassSpec("ghain", "غ", "غين", ("ghain", "ghayn", "غ")),
    ArASLClassSpec("fa", "ف", "فاء", ("fa", "faa", "ف")),
    ArASLClassSpec("gaaf", "ق", "قاف", ("gaaf", "qaf", "qaaf", "ق")),
    ArASLClassSpec("kaaf", "ك", "كاف", ("kaaf", "kaf", "ك")),
    ArASLClassSpec("laam", "ل", "لام", ("laam", "lam", "ل")),
    ArASLClassSpec("meem", "م", "ميم", ("meem", "mim", "م")),
    ArASLClassSpec("nun", "ن", "نون", ("nun", "noun", "noon", "ن")),
    ArASLClassSpec("ha", "ه", "هاء", ("ha", "haa_end", "ه", "هـ")),
    ArASLClassSpec("waw", "و", "واو", ("waw", "و")),
    ArASLClassSpec("yaa", "ي", "ياء", ("yaa", "ي")),
    ArASLClassSpec("toot", "ة", "تاء مربوطة", ("toot", "taa_marbuta", "ة")),
    ArASLClassSpec("ya", "ى", "ألف مقصورة", ("ya", "alif_maqsura", "ى")),
    ArASLClassSpec("la", "لا", "لام ألف", ("la", "laa", "لا")),
    ArASLClassSpec("al", "ال", "ال التعريف", ("al", "ال")),
)

CANONICAL_TO_SPEC: Dict[str, ArASLClassSpec] = {
    spec.canonical_folder: spec for spec in ARASL_CLASSES
}
ARABIC_TO_SPEC: Dict[str, ArASLClassSpec] = {
    spec.arabic_char: spec for spec in ARASL_CLASSES
}

_ALIAS_TO_SPEC: Dict[str, ArASLClassSpec] = {}
for _spec in ARASL_CLASSES:
    for _alias in _spec.folder_aliases:
        _ALIAS_TO_SPEC[_alias.lower()] = _spec

# Supported Arabic characters after normalization.
SUPPORTED_ARABIC_CHARS = set(ARABIC_TO_SPEC.keys())


def clean_arabic_text(
    text: str,
    normalize_ta_marbuta: bool = True,
    normalize_alif_maqsura: bool = True,
    normalize_hamza_letters: bool = True,
) -> str:
    """Clean and normalize Arabic text for letter-by-letter sign translation.

    Steps:
    1. Strip Arabic diacritics (tashkeel) and tatweel (kashida).
    2. Unify Alif variants (أ، إ، آ، ٱ -> ا).
    3. Optionally unify Alif Maqsura (ى -> ي) and Ta Marbuta (ة -> ه).
    4. Optionally map Hamza-on-carrier letters (ؤ -> و, ئ -> ي) so words remain spellable.
    5. Keep only supported Arabic letters and spaces, collapsing repeated whitespace.
    """
    if not text:
        return ""

    cleaned = _ARABIC_DIACRITICS_RE.sub("", text)
    cleaned = _TATWEEL_RE.sub("", cleaned)

    replacements = {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ٱ": "ا",
    }
    if normalize_alif_maqsura:
        replacements["ى"] = "ي"
    if normalize_ta_marbuta:
        replacements["ة"] = "ه"
    if normalize_hamza_letters:
        replacements["ؤ"] = "و"
        replacements["ئ"] = "ي"

    chars: List[str] = []
    for ch in cleaned:
        mapped = replacements.get(ch, ch)
        if mapped in SUPPORTED_ARABIC_CHARS:
            chars.append(mapped)
        elif mapped.isspace():
            chars.append(" ")
        # Ignore standalone punctuation, digits, or Latin symbols.

    normalized = _MULTI_SPACE_RE.sub(" ", "".join(chars)).strip()
    return normalized


def resolve_folder_spec(folder_name: str) -> Optional[ArASLClassSpec]:
    """Resolve an ArASL directory name (e.g. 'aleff', 'noun', 'toot') to its spec."""
    key = folder_name.strip().lower()
    if key in CANONICAL_TO_SPEC:
        return CANONICAL_TO_SPEC[key]
    return _ALIAS_TO_SPEC.get(key)


def format_class_label(folder_name: str) -> Tuple[str, str]:
    """Return (arabic_char, arabic_name) for a folder name, with safe fallback."""
    spec = resolve_folder_spec(folder_name)
    if spec is None:
        return folder_name, folder_name
    return spec.arabic_char, spec.arabic_name


def resolve_dataset_root(dataset_dir: str | Path, max_depth: int = 3) -> Optional[Path]:
    """Find the directory that directly contains the ArASL class subfolders.

    Users frequently extract the archive so that images live inside nested folders
    such as ``ArASL/ArASL_Database_54K_Final``. This inspects up to ``max_depth``
    nested directory levels.
    """
    base = Path(dataset_dir)
    if not base.exists() or not base.is_dir():
        return None

    def _matched_class_dirs(path: Path) -> int:
        return sum(
            1
            for entry in path.iterdir()
            if entry.is_dir() and resolve_folder_spec(entry.name) is not None
        )

    queue: List[Tuple[Path, int]] = [(base, 0)]
    while queue:
        current, depth = queue.pop(0)
        if _matched_class_dirs(current) >= 10:
            return current
        if depth < max_depth:
            for child in sorted(current.iterdir()):
                if child.is_dir():
                    queue.append((child, depth + 1))

    return base


def list_class_images(folder_path: Path) -> List[Path]:
    """Return sorted image file paths inside a class directory."""
    if not folder_path.exists() or not folder_path.is_dir():
        return []
    return sorted(
        p
        for p in folder_path.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )


def discover_dataset_folders(dataset_dir: str | Path) -> Dict[str, Path]:
    """Map canonical ArASL folder names (e.g. 'aleff') to actual directories on disk."""
    root = resolve_dataset_root(dataset_dir)
    if root is None:
        return {}

    discovered: Dict[str, Path] = {}
    for entry in sorted(root.iterdir()):
        if not entry.is_dir():
            continue
        spec = resolve_folder_spec(entry.name)
        if spec is not None and spec.canonical_folder not in discovered:
            discovered[spec.canonical_folder] = entry
    return discovered


def verify_dataset_structure(dataset_dir: str | Path) -> Dict[str, object]:
    """Inspect an ArASL dataset directory and report coverage against the 32 classes."""
    root = resolve_dataset_root(dataset_dir)
    discovered = discover_dataset_folders(dataset_dir)
    missing_classes = [
        spec.canonical_folder
        for spec in ARASL_CLASSES
        if spec.canonical_folder not in discovered
    ]

    image_counts: Dict[str, int] = {}
    total_images = 0
    for canonical_name, folder_path in discovered.items():
        count = len(list_class_images(folder_path))
        image_counts[canonical_name] = count
        total_images += count

    return {
        "resolved_root": str(root) if root else None,
        "found_classes": len(discovered),
        "expected_classes": len(ARASL_CLASSES),
        "missing_classes": missing_classes,
        "total_images": total_images,
        "image_counts": image_counts,
        "discovered_paths": {k: str(v) for k, v in discovered.items()},
    }


def pick_letter_image(
    char: str,
    discovered_folders: Dict[str, Path],
    sample_seed: Optional[int] = None,
) -> Optional[Path]:
    """Select an ArASL image file for a single normalized Arabic letter."""
    spec = ARABIC_TO_SPEC.get(char)
    if spec is None:
        return None

    fallback_folders = {
        "ه": ("ha", "toot"),
        "ي": ("yaa", "ya"),
        "ة": ("toot", "ha"),
        "ى": ("ya", "yaa"),
    }
    folder = discovered_folders.get(spec.canonical_folder)
    if folder is None:
        for candidate in fallback_folders.get(char, ()):
            folder = discovered_folders.get(candidate)
            if folder is not None:
                break

    if folder is None:
        return None

    images = list_class_images(folder)
    if not images:
        return None

    if sample_seed is None:
        # Pick a stable representative image from the middle of the folder.
        return images[len(images) // 2]

    rng = random.Random(sample_seed)
    return rng.choice(images)


def text_to_sign_sequence(
    text: str,
    dataset_dir: str | Path,
    normalize_ta_marbuta: bool = True,
    normalize_alif_maqsura: bool = True,
    use_ligatures: bool = False,
    sample_seed: Optional[int] = None,
) -> Tuple[str, List[Dict[str, Optional[str]]]]:
    """Convert raw Arabic text into an ordered sequence of ArASL sign tokens.

    Returns:
        (cleaned_text, tokens) where each token is a dict with keys:
        - type: "letter" | "space" | "missing"
        - char: Arabic character (or " " for space)
        - arabic_name: descriptive Arabic name
        - folder_name: canonical ArASL folder name
        - image_path: path string or None
    """
    cleaned = clean_arabic_text(
        text,
        normalize_ta_marbuta=normalize_ta_marbuta,
        normalize_alif_maqsura=normalize_alif_maqsura,
    )
    if not cleaned:
        return "", []

    discovered = discover_dataset_folders(dataset_dir)
    tokens: List[Dict[str, Optional[str]]] = []
    words = cleaned.split(" ")

    for word_idx, word in enumerate(words):
        i = 0
        while i < len(word):
            # Optional ligature support for "لا" and "ال" if available in dataset.
            if use_ligatures and i + 1 < len(word):
                pair = word[i : i + 2]
                if pair in ("لا", "ال"):
                    lig_spec = ARABIC_TO_SPEC[pair]
                    lig_folder = discovered.get(lig_spec.canonical_folder)
                    lig_images = list_class_images(lig_folder) if lig_folder else []
                    if lig_images:
                        if sample_seed is None:
                            img_path = lig_images[len(lig_images) // 2]
                        else:
                            img_path = random.Random(sample_seed + i + word_idx * 100).choice(lig_images)
                        tokens.append(
                            {
                                "type": "letter",
                                "char": pair,
                                "arabic_name": lig_spec.arabic_name,
                                "folder_name": lig_spec.canonical_folder,
                                "image_path": str(img_path),
                            }
                        )
                        i += 2
                        continue

            ch = word[i]
            spec = ARABIC_TO_SPEC.get(ch)
            token_seed = None if sample_seed is None else (sample_seed + i + word_idx * 100)
            img_path = pick_letter_image(ch, discovered, sample_seed=token_seed)
            if spec is not None and img_path is not None:
                tokens.append(
                    {
                        "type": "letter",
                        "char": ch,
                        "arabic_name": spec.arabic_name,
                        "folder_name": spec.canonical_folder,
                        "image_path": str(img_path),
                    }
                )
            else:
                tokens.append(
                    {
                        "type": "missing",
                        "char": ch,
                        "arabic_name": spec.arabic_name if spec else ch,
                        "folder_name": spec.canonical_folder if spec else None,
                        "image_path": None,
                    }
                )
            i += 1

        if word_idx < len(words) - 1:
            tokens.append(
                {
                    "type": "space",
                    "char": " ",
                    "arabic_name": "مسافة",
                    "folder_name": None,
                    "image_path": None,
                }
            )

    return cleaned, tokens


if __name__ == "__main__":
    sample_text = "السَّلَامُ عَلَيْكُمْ وَرَحْمَةُ اللَّهِ"
    cleaned_sample = clean_arabic_text(sample_text)
    print(f"Original: {sample_text}")
    print(f"Cleaned : {cleaned_sample}")
    print(f"Defined ArASL classes: {len(ARASL_CLASSES)}")
