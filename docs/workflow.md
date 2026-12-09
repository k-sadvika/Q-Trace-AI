# Q-Trace AI: Application Workflow

## 1. Introduction

Q-Trace AI follows a structured workflow to process customer complaints, verify uploaded images, identify recurring product-quality issues, and generate alerts.

The application uses Streamlit for the dashboard, FastAPI for backend processing, CLIP for image-product relevance verification, and SQLite for data storage.

The main objective is to identify repeated complaints associated with the same store, product, and issue within a rolling 24-hour period.

## 2. Overall Application Workflow

The application follows these major stages:

1. Customer complaint submission.
2. Complaint information validation.
3. Image requirement checking.
4. Image validation and AI-based verification.
5. Complaint storage.
6. Recurrence eligibility checking.
7. Distinct customer counting.
8. Alert generation or updating.
9. Dashboard result display.

## 3. Complaint Submission

The process begins when a customer submits a complaint through the Streamlit dashboard.

The complaint form collects the following information:

| Input | Description |
|---|---|
| Customer ID | Unique identifier of the customer |
| Karma Tier | Customer's assigned tier |
| Store ID | Identifier of the quick-commerce store |
| Product Name | Name of the reported product |
| Issue Type | Category of the complaint |
| Description | Optional explanation of the issue |
| Product Image | Image uploaded when required |

### Supported Karma Tiers

- Gold
- Silver
- Bronze
- Iron

### Supported Complaint Categories

- Expired
- Damaged
- Spoiled
- Wrong Item
- Missing Item

After submission, the dashboard sends the complaint information to the FastAPI backend through an HTTP request.

## 4. Backend Request Processing

The FastAPI backend receives the complaint through the `/complaints` endpoint.

The backend coordinates the following operations:

1. Receives the complaint request.
2. Passes the complaint information to the complaint analyzer.
3. Validates the submitted information.
4. Processes image information when required.
5. Saves the complaint record.
6. Invokes recurrence detection when the complaint is eligible.
7. Returns the processing result to the dashboard.

If the submitted complaint contains invalid information, the backend returns an appropriate validation error.

## 5. Complaint Validation

The complaint analyzer checks whether the submitted information satisfies the application's validation rules.

The following validations are performed:

- Customer ID must not be empty.
- Store ID must not be empty.
- Product name must not be empty.
- Karma tier must belong to the supported categories.
- Issue type must belong to the supported categories.
- Uploaded images must use an accepted file extension and valid image content.

### Image Requirement Checking

The system checks whether the selected complaint category requires an image.

| Complaint Category | Image Requirement |
|---|---|
| Expired | Required |
| Damaged | Required |
| Spoiled | Required |
| Wrong Item | Required |
| Missing Item | Not required |

If the complaint is Missing Item and no image is uploaded, the system assigns the status:

`No Image Required`

For other complaint categories, an image must be supplied.

## 6. Image Validation and Verification

When an image is required, it passes through two stages.

### 6.1 Image File Validation

The complaint analyzer checks:

- Whether the image file exists.
- Whether the file extension is supported.
- Whether the file contains valid image data.
- Whether the image is empty or invalid.

Supported image formats:

- JPG
- JPEG
- PNG
- WEBP

The system also calculates the SHA-256 hash of the uploaded image.

The hash is stored as image information but is not currently used to reject duplicate images.

### 6.2 CLIP-Based Image Verification

After file validation, the image is passed to the CLIP model.

Model:

`openai/clip-vit-base-patch32`

The model compares the uploaded image against two text descriptions: one representing the reported product and another representing an unrelated object.

A softmax operation is applied to the similarity scores to obtain the relative comparison score used by the application.

The resulting score represents relative similarity within the two-description comparison; it is not a calibrated probability.

The application assigns one of three statuses based on this score.

| Score | Verification Status |
|---|---|
| ≥ 0.75 | Verified |
| > 0.25 and < 0.75 | Pending Review |
| ≤ 0.25 | Rejected |

The verification result is returned to the backend.

**Important:** CLIP checks image-to-product relevance. It does not independently determine product expiry, damage, spoilage, or authenticity. A Verified result indicates image relevance, not confirmed product quality.