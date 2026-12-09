import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

MODEL_NAME = "openai/clip-vit-base-patch32"

_model = None
_processor = None

DEVICE = "cpu"


def load_clip_model():
    """Load the pretrained CLIP model once."""

    global _model, _processor

    if _model is None:
        _processor = CLIPProcessor.from_pretrained(MODEL_NAME)
        _model = CLIPModel.from_pretrained(MODEL_NAME)
        _model.to(DEVICE)
        _model.eval()

    return _model, _processor


def verify_product_image(image_path, product_name):
    """
    Compare an uploaded photograph with the reported product.

    Returns:
        Verified: Strong match
        Rejected: Strong mismatch
        Pending Review: Uncertain result
    """

    try:
        model, processor = load_clip_model()

        image = Image.open(image_path).convert("RGB")

        descriptions = [
            f"A photograph of {product_name}.",
            f"A photograph of an object unrelated to {product_name}."
        ]

        inputs = processor(
            text=descriptions,
            images=image,
            return_tensors="pt",
            padding=True
        )

        with torch.no_grad():
            outputs = model(**inputs)

            probabilities = outputs.logits_per_image.softmax(dim=1)[0]

        match_score = probabilities[0].item()

        if match_score >= 0.75:
            status = "Verified"
        elif match_score <= 0.25:
            status = "Rejected"
        else:
            status = "Pending Review"

        return {
            "status": status,
            "match_score": round(match_score, 4),
            "message": f"Image relevance assessment: {status}"
        }

    except Exception as error:
        return {
            "status": "Pending Review",
            "match_score": None,
            "message": f"AI verification unavailable: {str(error)}"
        }