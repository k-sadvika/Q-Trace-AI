
import hashlib
from pathlib import Path

from app.modules.image_verifier import verify_product_image


# Supported complaint categories
ISSUE_TYPES = [
    "Expired",
    "Damaged",
    "Spoiled",
    "Wrong Item",
    "Missing Item"
]


# Supported customer karma tiers
KARMA_TIERS = [
    "Gold",
    "Silver",
    "Bronze",
    "Iron"
]


# Supported image formats
SUPPORTED_IMAGE_FORMATS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


def validate_complaint(
    customer_id,
    karma_tier,
    store_id,
    product_name,
    issue_type
):
    """Validate the basic complaint information."""

    if not customer_id or not customer_id.strip():
        raise ValueError("Customer ID is required.")

    if not store_id or not store_id.strip():
        raise ValueError("Store ID is required.")

    if not product_name or not product_name.strip():
        raise ValueError("Product name is required.")

    if karma_tier not in KARMA_TIERS:
        raise ValueError("Invalid customer karma tier.")

    if issue_type not in ISSUE_TYPES:
        raise ValueError("Invalid complaint type.")

    return True


def calculate_image_hash(image_path):
    """Generate a SHA-256 hash for an uploaded image."""

    path = Path(image_path)

    if not path.exists() or not path.is_file():
        raise ValueError("Uploaded image does not exist.")

    if path.suffix.lower() not in SUPPORTED_IMAGE_FORMATS:
        raise ValueError("Unsupported image format.")

    image_bytes = path.read_bytes()

    if not image_bytes:
        raise ValueError("Uploaded image is empty.")

    # Check actual image file signatures
    is_png = image_bytes.startswith(b"\x89PNG\r\n\x1a\n")

    is_jpeg = image_bytes.startswith(b"\xff\xd8\xff")

    is_webp = (
        image_bytes.startswith(b"RIFF")
        and image_bytes[8:12] == b"WEBP"
    )

    if not (is_png or is_jpeg or is_webp):
        raise ValueError("File is not a supported image.")

    return hashlib.sha256(image_bytes).hexdigest()


def validate_complaint_image(
    issue_type,
    image_path=None,
    product_name=None
):
    """Validate the uploaded image and check product relevance."""

    # Missing Item complaints do not require photographs
    if not image_path:

        if issue_type == "Missing Item":
            return {
                "image_hash": None,
                "image_status": "No Image Required",
                "match_score": None
            }

        raise ValueError(
            "A product photograph is required for this complaint."
        )

    # Calculate image hash
    image_hash = calculate_image_hash(image_path)

    # Verify image relevance using the CLIP model
    verification = verify_product_image(
        image_path,
        product_name
    )

    return {
        "image_hash": image_hash,
        "image_status": verification["status"],
        "match_score": verification["match_score"]
    }


def process_complaint(
    customer_id,
    karma_tier,
    store_id,
    product_name,
    issue_type,
    image_path=None
):
    """Validate and process a customer complaint."""

    # Step 1: Validate complaint information
    validate_complaint(
        customer_id,
        karma_tier,
        store_id,
        product_name,
        issue_type
    )

    # Step 2: Validate photograph and perform AI verification
    image_result = validate_complaint_image(
        issue_type=issue_type,
        image_path=image_path,
        product_name=product_name
    )

    # Step 3: Return processed complaint information
    return {
        "customer_id": customer_id.strip(),
        "karma_tier": karma_tier,
        "store_id": store_id.strip(),
        "product_name": product_name.strip(),
        "issue_type": issue_type,
        "image_path": str(image_path) if image_path else None,
        "image_hash": image_result["image_hash"],
        "image_status": image_result["image_status"],
        "match_score": image_result["match_score"],
        "status": image_result["image_status"]
    }