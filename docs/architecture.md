# Q-Trace AI
### AI-Powered Recurring Product Quality Issue Detection for Quick-Commerce Stores

## 1. Project Overview

Q-Trace AI is a locally developed application designed to identify recurring product-quality complaints within individual quick-commerce stores.

Customers can submit complaints about products such as groceries and other store items. The system uses a pretrained CLIP (Contrastive Language–Image Pre-training) model to assess whether an uploaded photograph is relevant to the reported product.

Eligible complaints are analysed to identify recurring issues. When at least three distinct customers report the same product issue at the same store within a rolling 24-hour period, the system generates an alert for further investigation.

The application combines AI-based image relevance assessment, backend API processing, database management, and recurrence detection through an interactive dashboard.

## 2. Project Objectives

- Collect customer complaints about product-quality issues.
- Validate complaint information and uploaded photographs.
- Use an AI model to assess image-to-product relevance.
- Identify recurring complaints within individual stores.
- Count distinct customers reporting the same issue.
- Generate alerts when complaint frequency reaches the defined threshold.
- Provide a dashboard for monitoring complaints, alerts, and analytics.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend API |
| Streamlit | Interactive dashboard |
| PyTorch | Deep learning framework |
| Hugging Face Transformers | CLIP model implementation |
| CLIP | Image-to-product relevance assessment |
| SQLite | Local database |
| Pandas | Data handling and analysis |
| Plotly | Dashboard visualisations |
| Pillow | Image processing |
| Uvicorn | Backend server |

## 4. System Architecture

Q-Trace AI consists of six main application components.

### 4.1 Streamlit Dashboard
Provides the user interface for submitting complaints, uploading product photographs, viewing complaint results, monitoring alerts, and exploring analytics.

### 4.2 FastAPI Backend
Receives complaint information from the dashboard and coordinates validation, image verification, database operations, and recurrence detection.

### 4.3 Complaint Analyzer
Validates complaint details, checks image file formats and signatures, and calculates SHA-256 image hashes.

### 4.4 Image Verification Module
Uses the pretrained CLIP model to assess whether an uploaded photograph is relevant to the reported product.

### 4.5 Recurrence Detection Module
Counts distinct eligible customers reporting the same product issue at the same store within the configured time window. It generates or updates alerts when the threshold is reached.

### 4.6 Database
SQLite stores complaint records and generated alerts locally.

## 5. Application Workflow

1. A customer submits a complaint through the Streamlit dashboard.
2. The FastAPI backend receives the complaint information.
3. The complaint analyzer validates the submitted details.
4. The system checks whether a product photograph is required.
5. If an image is provided, its file format, content signature, and file data are validated.
6. The CLIP model compares the photograph against text descriptions of the reported product and an unrelated object.
7. The complaint receives one of the following image statuses:
   - Verified
   - Rejected
   - Pending Review
8. Missing Item complaints submitted without photographs receive the status No Image Required.
9. The complaint is stored in the SQLite database.
10. Only Verified and No Image Required complaints are considered for recurrence detection.
11. The system counts distinct customers reporting the same product issue at the same store within 24 hours.
12. When the count reaches three, a store-level alert is generated or an existing alert is updated.
13. The dashboard displays the complaint records and generated alerts.

## 6. Recurrence Detection Rules

The recurrence detection module identifies repeated product-quality complaints using the following configuration:

| Parameter | Configuration |
|---|---|
| Complaint threshold | 3 distinct customers |
| Time window | Rolling 24 hours |
| Grouping criteria | Store ID, product name, issue type |
| Eligible statuses | Verified, No Image Required |
| Database | SQLite |

### Recurrence Detection Logic

- Complaints are grouped using store ID, product name, and issue type.
- Only complaints submitted within the rolling 24-hour window are considered.
- The system counts distinct customer IDs rather than total complaint records.
- Repeated complaints from the same customer do not increase the distinct-customer count.
- Rejected and Pending Review complaints are excluded.
- An alert is generated when the number of distinct eligible customers reaches three.
- If an alert already exists for the matching complaint group, its customer count is updated.

The generated alert indicates that a recurring issue requires investigation. It does not confirm that a product defect has occurred.

## 7. Supported Complaint Categories

The application supports five complaint categories:

| Complaint Category | Photograph Required |
|---|---|
| Expired | Yes |
| Damaged | Yes |
| Spoiled | Yes |
| Wrong Item | Yes |
| Missing Item | No |

Missing Item complaints do not require a product photograph because the reported issue concerns an absent item.

## 8. AI Model

Q-Trace AI uses the pretrained CLIP model:

`openai/clip-vit-base-patch32`

CLIP is a vision-language model that compares images with text descriptions.

### Image Verification Process

The application compares an uploaded photograph against two text descriptions:

1. A text description representing the reported product.
2. A text description representing an object unrelated to the reported product.

The model produces similarity scores for the image-text comparisons. A softmax operation is applied to obtain the relative comparison score used by the application.

### Image Verification Thresholds

The project uses manually configured thresholds:

| Match Score | Image Status |
|---|---|
| 0.75 and above | Verified |
| Above 0.25 and below 0.75 | Pending Review |
| 0.25 and below | Rejected |

These scores represent relative similarity within the two-description comparison. They are not calibrated probabilities.

### Scope of AI Verification

The CLIP model assesses image-to-product relevance. It does not independently determine:

- Whether a product is expired.
- Whether a product is damaged.
- Whether food is spoiled.
- Whether a product is authentic.
- Whether an uploaded photograph genuinely represents the customer's purchase.

Therefore, a Verified result indicates image relevance, not confirmed product quality.

## 9. Project Structure

The project follows a modular Python application structure.

```text
Quality-Loop-AI/
│
├── app/
│   ├── core/
│   │   └── __init__.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   └── database.py
│   │
│   ├── modules/
│   │   ├── __init__.py
│   │   ├── complaint_analyzer.py
│   │   ├── image_verifier.py
│   │   └── recurrence_detector.py
│   │
│   ├── utils/
│   │   └── __init__.py
│   │
│   ├── __init__.py
│   ├── main.py
│   └── dashboard.py
│
├── data/
│   ├── test_images/
│   ├── uploads/
│
├── docs/
│   ├── architecture.md
│   ├── workflow.md
│   ├── testing.md
│   ├── demo_guide.md
│   └── screenshots/
│
├── .gitignore
├── requirements.txt
└── README.md
```

### Important Application Files

| File | Description |
|---|---|
| `app/main.py` | FastAPI backend and complaint API |
| `app/dashboard.py` | Streamlit dashboard |
| `app/modules/complaint_analyzer.py` | Complaint validation and image checks |
| `app/modules/image_verifier.py` | CLIP-based image verification |
| `app/modules/recurrence_detector.py` | Recurring complaint detection |
| `app/database/database.py` | SQLite database operations |
| `requirements.txt` | Python dependencies |

## 10. Installation and Setup

### Prerequisites

- Windows 11
- Python 3.12
- Visual Studio Code
- Internet connection for installing dependencies and downloading the CLIP model initially

### Step 1: Open the Project

Open the `Quality-Loop-AI` project folder in Visual Studio Code.

### Step 2: Create a Virtual Environment

Open the VS Code terminal and execute:

```powershell
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install CPU-Compatible PyTorch

Install the CPU-compatible versions of PyTorch and Torchvision:

```powershell
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

The application is configured for CPU-based inference and does not require a CUDA-enabled installation.

### Step 5: Install Remaining Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 6: Start the Backend

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

The FastAPI backend will be available at:

`http://127.0.0.1:8000`

### Step 7: Start the Dashboard

Open another VS Code terminal, activate the virtual environment, and execute:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run app/dashboard.py
```

The Streamlit dashboard will be available at:

`http://localhost:8501`

The backend and dashboard must both be running while using the application.

### Initial Model Download

The pretrained CLIP model is downloaded from Hugging Face when it is first loaded. An internet connection is required for the initial download. The downloaded model can subsequently be loaded from the local cache.

## 11. Database Management

Q-Trace AI uses SQLite for local data storage. The active database is:

`data/q_trace.db`

The application maintains two primary tables.

### 11.1 Complaints Table

Stores information about submitted complaints.

| Field | Description |
|---|---|
| Customer ID | Identifier of the customer |
| Karma Tier | Customer tier |
| Store ID | Store associated with the complaint |
| Product Name | Reported product |
| Issue Type | Selected complaint category |
| Description | Optional complaint description |
| Image Path | Location of the uploaded photograph |
| Image Hash | SHA-256 hash of the image |
| Image Status | Verification result |
| Match Score | Relative CLIP comparison score |
| Timestamp | Complaint submission time |

### 11.2 Alerts Table

Stores recurring complaint alerts.

| Field | Description |
|---|---|
| Store ID | Store associated with the alert |
| Product Name | Product involved |
| Issue Type | Recurring complaint category |
| Unique Customer Count | Number of distinct customers |
| Complaint Threshold | Configured threshold |
| Time Window | Recurrence detection period |
| Alert Status | Current investigation status |
| Creation Timestamp | Alert creation time |

## 12. Testing and Validation

The application was tested using controlled complaint submissions and different input scenarios.

The testing process covered:

- Valid complaint submission.
- Review of customer tier validation logic.
- Review of complaint category validation logic.
- Review of image file validation logic.
- CLIP image relevance assessment.
- Rejected image handling.
- Missing Item complaints without photographs.
- Recurrence detection using three distinct customers.
- Duplicate complaint submissions from the same customer.
- Exclusion of ineligible complaints from recurrence detection.
- Backend startup and dashboard functionality.

### Recurrence Detection Test

A controlled test was performed using three distinct customer IDs for the same store, product, and complaint category.

One customer submitted the complaint twice.

The resulting database contained four complaint records, but the recurrence detector counted only three distinct customers.

The system generated an alert when the unique customer count reached the configured threshold of three.

This test demonstrated that repeated submissions from the same customer do not artificially increase the recurrence count.

Detailed testing information is available in `docs/testing.md`.

## 13. Current System Limitations

- CLIP assesses image-to-product relevance rather than actual product condition.
- Image verification depends on manually configured thresholds.
- The system does not currently implement duplicate-image rejection.
- Product names are compared using exact text matching in recurrence detection.
- Product-name variations and capitalization differences may be treated as separate entries.
- Alerts indicate recurring complaints requiring investigation; they do not establish that a product-quality defect has been confirmed.
- The application currently runs locally and uses CPU-based model inference.
- Authentication and role-based access control are not currently implemented.

## 14. Future Enhancements

Potential improvements include:

- Product-name normalisation.
- More advanced image verification techniques.
- Duplicate-image detection and handling.
- Improved alert lifecycle management.
- Authentication and role-based access control.
- Additional store-level analytics.
- Evaluation using a larger labelled image dataset.
- Improved model evaluation and threshold calibration.

## 15. Project Outcome

Q-Trace AI demonstrates how computer vision, backend API development, database management, and recurrence analysis can be combined to identify patterns in customer product-quality complaints.

The application uses a pretrained CLIP model to assess image-to-product relevance and a recurrence detection mechanism to identify repeated complaints from distinct customers.

By generating store-level alerts when complaint frequency reaches a predefined threshold, the system helps store managers identify recurring issues that may require further investigation.

The project demonstrates the practical integration of AI-based image analysis, Python application development, and data-driven complaint monitoring in a local quick-commerce use case.