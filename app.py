"""Unified Streamlit UI for the Bidirectional ArASL Translator (Sign <-> Text)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageOps
import streamlit as st
import torch
from torch import nn
from torchvision import models, transforms

from letters import (
    format_class_label,
    text_to_sign_sequence,
    verify_dataset_structure,
)

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)

st.set_page_config(
    page_title="مترجم لغة الإشارة العربية (ArASL)",
    page_icon=":material/sign_language:",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_rtl_styles() -> None:
    """Apply RTL text direction only inside content areas without breaking sidebar chrome."""
    st.html(
        """
        <style>
        /* Scope RTL strictly to inner content containers so Streamlit's sidebar collapse
           and top header chrome keep their native LTR layout and hide cleanly. */
        [data-testid="stMainBlockContainer"],
        [data-testid="stSidebarUserContent"] {
            direction: rtl;
            text-align: right;
        }
        [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] {
            direction: rtl;
        }
        .main-banner {
            background: linear-gradient(135deg, #0f4c81 0%, #1b7f79 100%);
            color: #ffffff;
            padding: 1.25rem 1.5rem;
            border-radius: 14px;
            margin-bottom: 0.9rem;
            direction: rtl;
            text-align: right;
        }
        .main-banner h1 {
            margin: 0 0 0.35rem 0;
            font-size: 1.8rem;
            color: #ffffff;
        }
        .main-banner p {
            margin: 0;
            opacity: 0.95;
            font-size: 0.96rem;
            color: #ffffff;
        }
        .prediction-box {
            background-color: var(--secondary-background-color);
            border: 2px solid #0f4c81;
            border-radius: 12px;
            padding: 1rem;
            text-align: center;
            margin: 0.5rem 0 0.75rem 0;
        }
        .prediction-char {
            font-size: 3.1rem;
            font-weight: 800;
            color: var(--primary-color, #38bdf8);
            line-height: 1.2;
        }
        .prediction-meta {
            font-size: 0.98rem;
            color: var(--text-color);
            margin-top: 0.3rem;
        }
        .word-builder-box {
            background-color: var(--secondary-background-color);
            border: 1px dashed rgba(128, 128, 128, 0.6);
            border-radius: 10px;
            padding: 0.75rem 1rem;
            font-size: 1.35rem;
            font-weight: 700;
            color: var(--text-color);
            min-height: 3.1rem;
            direction: rtl;
            text-align: right;
        }
        .space-card {
            height: 110px;
            border: 2px dashed rgba(148, 163, 184, 0.7);
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            background-color: var(--secondary-background-color);
            color: var(--text-color);
            font-weight: 700;
            font-size: 0.92rem;
        }
        .missing-card {
            height: 110px;
            border: 2px solid #ef4444;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            background-color: rgba(239, 68, 68, 0.12);
            color: #ef4444;
            font-weight: 700;
            font-size: 1.2rem;
        }
        </style>
        """
    )


def build_mobilenet_architecture(num_classes: int) -> nn.Module:
    """Instantiate MobileNetV2 with the matching classification head."""
    model = models.mobilenet_v2(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.3),
        nn.Linear(in_features, num_classes),
    )
    return model


@st.cache_data(show_spinner=False)
def get_cached_dataset_summary(dataset_dir: str) -> Dict[str, object]:
    """Cache the ArASL dataset folder and image count scan across reruns."""
    return verify_dataset_structure(dataset_dir)


@st.cache_data(show_spinner=False)
def get_cached_sign_sequence(
    user_text: str,
    dataset_dir: str,
    normalize_ta_marbuta: bool,
    normalize_alif_maqsura: bool,
    use_ligatures: bool,
    sample_seed: Optional[int],
) -> Tuple[str, List[Dict[str, Optional[str]]]]:
    """Cache Text-to-Sign folder lookups and image selection across UI reruns."""
    return text_to_sign_sequence(
        user_text,
        dataset_dir=dataset_dir,
        normalize_ta_marbuta=normalize_ta_marbuta,
        normalize_alif_maqsura=normalize_alif_maqsura,
        use_ligatures=use_ligatures,
        sample_seed=sample_seed,
    )


@st.cache_resource(show_spinner=False)
def load_trained_model(checkpoint_path_str: str) -> Tuple[Optional[Dict[str, object]], Optional[str]]:
    """Load the saved MobileNetV2 checkpoint safely."""
    ckpt_path = Path(checkpoint_path_str)
    if not ckpt_path.exists() or not ckpt_path.is_file():
        return None, f"ملف النموذج غير موجود في المسار: {ckpt_path}"

    try:
        checkpoint = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        class_names: List[str] = checkpoint["class_names"]
        img_size = int(checkpoint.get("img_size", 224))
        model = build_mobilenet_architecture(len(class_names))
        model.load_state_dict(checkpoint["model_state_dict"])
        model.eval()

        eval_tf = transforms.Compose(
            [
                transforms.Resize((img_size, img_size)),
                transforms.ToTensor(),
                transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
            ]
        )
        return {
            "model": model,
            "class_names": class_names,
            "class_to_arabic": checkpoint.get("class_to_arabic", {}),
            "img_size": img_size,
            "val_acc": checkpoint.get("val_acc"),
            "test_acc": checkpoint.get("test_acc"),
            "test_macro_f1": checkpoint.get("test_macro_f1"),
            "transform": eval_tf,
        }, None
    except Exception as exc:
        return None, f"تعذر تحميل النموذج: {exc}"


def predict_sign_image(
    pil_image: Image.Image,
    bundle: Dict[str, object],
    top_k: int = 3,
) -> List[Dict[str, object]]:
    """Predict top-k ArASL classes for a PIL image."""
    model: nn.Module = bundle["model"]  # type: ignore[assignment]
    class_names: List[str] = bundle["class_names"]  # type: ignore[assignment]
    class_to_arabic: Dict[str, Dict[str, str]] = bundle["class_to_arabic"]  # type: ignore[assignment]
    eval_tf: transforms.Compose = bundle["transform"]  # type: ignore[assignment]

    tensor = eval_tf(pil_image.convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        logits = model(tensor)
        probs = torch.softmax(logits, dim=1).squeeze(0)

    k = min(top_k, len(class_names))
    top_probs, top_indices = torch.topk(probs, k=k)

    results: List[Dict[str, object]] = []
    for prob, idx in zip(top_probs.tolist(), top_indices.tolist()):
        folder_name = class_names[idx]
        if folder_name in class_to_arabic:
            ar_char = class_to_arabic[folder_name]["char"]
            ar_name = class_to_arabic[folder_name]["name"]
        else:
            ar_char, ar_name = format_class_label(folder_name)

        results.append(
            {
                "folder_name": folder_name,
                "char": ar_char,
                "name": ar_name,
                "confidence": float(prob),
            }
        )
    return results


def render_sidebar() -> Tuple[str, str]:
    """Render dataset/model configuration and evaluation artifacts in the sidebar."""
    with st.sidebar:
        st.header("إعدادات المشروع")
        dataset_dir = st.text_input(
            "مسار مجلد بيانات ArASL",
            value="data/ArASL",
            key="dataset_dir_input",
            help="المجلد الذي يحتوي على مجلدات الحروف الـ 32 (مثل aleff, bb, taa...).",
        )
        checkpoint_path = st.text_input(
            "مسار النموذج المدرب (.pt)",
            value="artifacts/arasl_mobilenetv2.pt",
            key="checkpoint_path_input",
        )

        st.divider()
        st.subheader("حالة مجموعة البيانات (ArASL)")
        summary = get_cached_dataset_summary(dataset_dir)
        found = int(summary["found_classes"])
        expected = int(summary["expected_classes"])
        total_images = int(summary["total_images"])

        if found > 0:
            st.success(f"تم العثور على {found} من {expected} فئة ({total_images:,} صورة).")
            if summary["missing_classes"]:
                st.warning(
                    "فئات غير موجودة: " + ", ".join(summary["missing_classes"])  # type: ignore[arg-type]
                )
        else:
            st.error("لم يتم العثور على مجلدات ArASL في المسار المحدد.")
            st.caption("قم بتنزيل بيانات ArASL وفك ضغطها داخل `data/ArASL` أو عدّل المسار أعلاه.")

        st.divider()
        st.subheader("معلومات النموذج والتقييم")
        model_bundle, model_err = load_trained_model(checkpoint_path)
        if model_bundle is not None:
            test_acc = model_bundle.get("test_acc")
            macro_f1 = model_bundle.get("test_macro_f1")
            st.success("تم تحميل نموذج MobileNetV2 بنجاح.")
            if isinstance(test_acc, (int, float)):
                st.metric("دقة الاختبار (Test Accuracy)", f"{test_acc * 100:.2f}%")
            if isinstance(macro_f1, (int, float)):
                st.metric("معدل F1 (Macro F1)", f"{macro_f1 * 100:.2f}%")
        else:
            st.warning(model_err or "النموذج غير محمّل بعد.")
            st.caption("درّب النموذج أولًا عبر `python train.py --data-dir data/ArASL`.")

        metrics_path = Path(checkpoint_path).parent / "metrics.json"
        cm_path = Path(checkpoint_path).parent / "confusion_matrix.png"
        if metrics_path.exists() or cm_path.exists():
            eval_exp = st.expander("عرض تفاصيل التقييم ومصفوفة الأخطاء", on_change="rerun")
            if eval_exp.open:
                with eval_exp:
                    if metrics_path.exists():
                        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
                        st.write(
                            f"حجم التدريب: {metrics.get('train_size', '-')}"
                            f" | التحقق: {metrics.get('val_size', '-')}"
                            f" | الاختبار: {metrics.get('test_size', '-')}"
                        )
                    if cm_path.exists():
                        st.image(
                            str(cm_path),
                            caption="مصفوفة الأخطاء (Confusion Matrix)",
                            alt="مصفوفة الأخطاء لنموذج MobileNetV2 عبر فئات ArASL الـ 32",
                            width="stretch",
                        )

        st.divider()
        st.info(
            "الترجمة ثنائية الاتجاه للتهجئة بالحروف (32 حرفًا من ArASL).\n\n"
            "العمل المستقبلي: ترجمة الجمل الكاملة، الأفاتار، الصوت، والتصوير الميداني.",
            title="نطاق التسليم",
        )

    return dataset_dir, checkpoint_path


def render_sign_to_text_panel(checkpoint_path: str) -> None:
    """Render the Sign-to-Text translation section."""
    st.subheader(":material/pan_tool: من إشارة إلى نص عربي (Sign-to-Text)")
    st.caption("ارفع صورة ليد تؤدي حرفًا أو التقطها بالكاميرا للتعرف على الحرف باستخدام MobileNetV2.")

    input_mode = st.segmented_control(
        "طريقة إدخال الصورة",
        options=["رفع صورة (ثابتة)", "التقاط بالكاميرا"],
        default="رفع صورة (ثابتة)",
        key="input_mode",
    )
    if input_mode is None:
        input_mode = "رفع صورة (ثابتة)"

    uploaded_file = None
    if input_mode == "رفع صورة (ثابتة)":
        uploaded_file = st.file_uploader(
            "اختر صورة لإشارة حرف عربي (JPG / PNG)",
            type=["jpg", "jpeg", "png", "bmp", "webp"],
            key="sign_uploader",
        )
    else:
        uploaded_file = st.camera_input(
            "التقط صورة ليدك وهي تؤدي الحرف",
            key="sign_camera",
        )

    col_opt1, col_opt2 = st.columns(2)
    with col_opt1:
        mirror_image = st.checkbox(
            "عكس الصورة أفقيًا (للكاميرا الأمامية)",
            value=False,
            key="mirror_image",
        )
    with col_opt2:
        match_arasl_style = st.checkbox(
            "تحويل لرمادي متباين (يحاكي صور ArASL)",
            value=(input_mode == "التقاط بالكاميرا"),
            key="match_arasl_style",
        )

    model_bundle, model_err = load_trained_model(checkpoint_path)

    if uploaded_file is not None:
        raw_image = Image.open(uploaded_file).convert("RGB")
        proc_image = raw_image.copy()
        if mirror_image:
            proc_image = ImageOps.mirror(proc_image)
        if match_arasl_style:
            proc_image = ImageOps.autocontrast(ImageOps.grayscale(proc_image)).convert("RGB")

        img_col, res_col = st.columns([1, 1])
        with img_col:
            st.image(
                proc_image,
                caption="الصورة المدخلة للنموذج",
                alt="صورة اليد المدخلة لتصنيف حرف لغة الإشارة العربية",
                width="stretch",
            )

        with res_col:
            if model_bundle is None:
                st.error(model_err or "النموذج غير جاهز.")
            else:
                predictions = predict_sign_image(proc_image, model_bundle, top_k=3)
                top1 = predictions[0]
                st.html(
                    f"""
                    <div class="prediction-box">
                        <div class="prediction-char">{top1['char']}</div>
                        <div class="prediction-meta">
                            <strong>{top1['name']}</strong> | فئة ArASL: <code>{top1['folder_name']}</code><br/>
                            نسبة الثقة: <strong>{top1['confidence'] * 100:.1f}%</strong>
                        </div>
                    </div>
                    """
                )

                st.markdown("**أعلى 3 توقعات:**")
                for pred in predictions:
                    st.progress(
                        min(1.0, max(0.0, float(pred["confidence"]))),
                        text=f"{pred['char']} ({pred['name']}) — {pred['confidence'] * 100:.1f}%",
                    )

                if st.button(
                    "إضافة الحرف إلى النص المجمّع",
                    icon=":material/add:",
                    key="append_letter_btn",
                    width="stretch",
                ):
                    st.session_state["assembled_text"] += str(top1["char"])
    else:
        st.info("بانتظار رفع صورة أو التقاط لقطة بالكاميرا.")

    st.markdown("**الكلمة / الجملة المجمّعة من الإشارات:**")
    st.html(
        f'<div class="word-builder-box">{st.session_state["assembled_text"] or "—"}</div>'
    )
    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("مسافة", icon=":material/space_bar:", key="space_btn", width="stretch"):
            st.session_state["assembled_text"] += " "
            st.rerun()
    with b2:
        if st.button("حذف آخر حرف", icon=":material/backspace:", key="backspace_btn", width="stretch"):
            st.session_state["assembled_text"] = st.session_state["assembled_text"][:-1]
            st.rerun()
    with b3:
        if st.button("مسح الكل", icon=":material/delete:", key="clear_btn", width="stretch"):
            st.session_state["assembled_text"] = ""
            st.rerun()


def render_text_to_sign_panel(dataset_dir: str) -> None:
    """Render the Text-to-Sign translation section."""
    st.subheader(":material/translate: من نص عربي إلى إشارة (Text-to-Sign)")
    st.caption("أدخل كلمة أو جملة عربية ليتم تنظيفها وعرض صور إشارات الحروف بالترتيب من بيانات ArASL.")

    ex_cols = st.columns(4)
    examples = ["مرحبا", "السلام عليكم", "لغة الاشارة", "مصر"]
    for col, example in zip(ex_cols, examples):
        with col:
            if st.button(example, key=f"ex_{example}", width="stretch"):
                st.session_state["tts_input"] = example
                st.rerun()

    user_text = st.text_input(
        "النص العربي",
        key="tts_input",
        placeholder="اكتب كلمة أو جملة عربية هنا...",
    )

    opt_a, opt_b, opt_c = st.columns(3)
    with opt_a:
        norm_ta = st.checkbox("توحيد (ة ← ه)", value=True, key="norm_ta")
    with opt_b:
        norm_ya = st.checkbox("توحيد (ى ← ي)", value=True, key="norm_ya")
    with opt_c:
        use_ligatures = st.checkbox("استخدام إشارتي (لا / ال)", value=False, key="use_ligatures")

    if st.button(
        "تبديل عينة صور الإشارة",
        icon=":material/refresh:",
        key="shuffle_samples_btn",
        width="content",
    ):
        st.session_state["sample_seed"] += 1

    seed_val: Optional[int] = (
        None if st.session_state["sample_seed"] == 0 else int(st.session_state["sample_seed"])
    )

    cleaned_text, tokens = get_cached_sign_sequence(
        user_text,
        dataset_dir=dataset_dir,
        normalize_ta_marbuta=norm_ta,
        normalize_alif_maqsura=norm_ya,
        use_ligatures=use_ligatures,
        sample_seed=seed_val,
    )

    st.markdown(f"**النص بعد التنظيف والتطبيع:** `{cleaned_text or '—'}`")

    if not tokens:
        st.info("أدخل نصًا عربيًا صالحًا لعرض ترجمة الحروف بالإشارة.")
        return

    cols_per_row = 5
    for start in range(0, len(tokens), cols_per_row):
        row_tokens = tokens[start : start + cols_per_row]
        cols = st.columns(cols_per_row)
        for offset, token in enumerate(row_tokens):
            with cols[offset]:
                token_type = token["type"]
                if token_type == "space":
                    st.html('<div class="space-card">مسافة<br/>بين كلمتين</div>')
                elif token_type == "letter" and token["image_path"]:
                    st.image(
                        token["image_path"],
                        caption=f"{token['char']} ({token['folder_name']})",
                        alt=f"إشارة الحرف العربي {token['char']} ({token['arabic_name']})",
                        width="stretch",
                    )
                else:
                    st.html(f'<div class="missing-card">{token["char"]}</div>')
                    st.caption(f"صورة '{token['char']}' غير متوفرة")


def main() -> None:
    st.session_state.setdefault("assembled_text", "")
    st.session_state.setdefault("tts_input", "مرحبا بكم")
    st.session_state.setdefault("sample_seed", 0)

    inject_rtl_styles()

    st.html(
        """
        <div class="main-banner">
            <h1>مترجم لغة الإشارة العربية ثنائي الاتجاه (ArASL)</h1>
            <p>ترجمة التهجئة بالحروف (32 حرفًا) بين لغة الإشارة العربية والنص العربي اعتمادًا على مجموعة بيانات ArASL ونموذج MobileNetV2.</p>
        </div>
        """
    )

    st.warning(
        "دقة التصنيف على الصور الثابتة المماثلة لبيانات ArASL أعلى من اللقطات الحية عبر الكاميرا لاختلاف الإضاءة والخلفيات. "
        "النطاق الحالي مخصص للتهجئة بالحروف، بينما الكلمات الكاملة والأفاتار والصوت ضمن العمل المستقبلي.",
        title="ملاحظة العرض والتقييم",
        icon=":material/info:",
    )

    dataset_dir, checkpoint_path = render_sidebar()

    col1, col2 = st.columns(2, gap="large")
    with col1:
        render_sign_to_text_panel(checkpoint_path)
    with col2:
        render_text_to_sign_panel(dataset_dir)


if __name__ == "__main__":
    main()
