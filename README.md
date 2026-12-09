# Q-Trace AI
### AI-Powered Recurring Product Quality Issue Detection for Quick-Commerce Stores

## 1. Project Overview

Q-Trace AI is a locally developed application designed to identify recurring product-quality complaints within individual quick-commerce stores.

Customers can submit complaints about products such as groceries and other store items. The system uses a pretrained CLIP (Contrastive Language–Image Pre-training) model to assess whether an uploaded photograph is relevant to the reported product.

Verified complaints are analysed to identify recurring issues. When at least three distinct customers report the same product issue at the same store within a 24-hour period, the system generates an alert for further investigation.

## 2. Objectives

- Collect customer complaints about product-quality issues.
- Validate complaint information and uploaded photographs.
- Use an AI model to assess image-to-product relevance.
- Identify recurring complaints within individual stores.
- Count distinct customers reporting the same issue.
- Generate alerts when complaint frequency reaches the defined threshold.
- Provide a dashboard for monitoring complaints and alerts.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend API |
| Streamlit | Interactive dashboard |
| PyTorch | Deep learning framework |
| Hugging Face Transformers | CLIP model implementation |
| CLIP | Image-to-text relevance assessment |
| SQLite | Local database |
| Pandas | Data handling |
| Plotly | Dashboard visualisations |
| Pillow | Image processing |
| Uvicorn | Backend server |

## 4. System Architecture

The application consists of five main components:

1. **Streamlit Dashboard:** Provides the interface for submitting complaints and viewing results.
2. **FastAPI Backend:** Receives complaint information and coordinates processing.
3. **Complaint Analyzer:** Validates complaint details, checks image files, and calculates SHA-256 image hashes.
4. **Image Verification Module:** Uses the pretrained CLIP model to assess image-to-product relevance.
5. **Recurrence Detection Module:** Counts distinct eligible customers and generates store-level alerts.

SQLite stores complaint records and generated alerts.

## 5. Application Workflow

1. A customer submits a complaint through the dashboard.
2. The backend validates the complaint information.
3. The system checks whether a product photograph is required.
4. If an image is provided, its format and file signature are validated.
5. The CLIP model compares the photograph against text descriptions of the reported product and an unrelated object.
6. The complaint receives one of three image statuses:
   - Verified
   - Rejected
   - Pending Review
7. Missing Item complaints without photographs receive the status No Image Required.
8. Eligible complaints are stored and considered for recurrence detection.
9. The system counts distinct customers reporting the same product issue at the same store within 24 hours.
10. An alert is generated when the count reaches three.

## 6. Recurrence Detection Rules

The recurrence detection module uses the following conditions:

| Parameter | Configuration |
|---|---|
| Complaint threshold | 3 distinct customers |
| Time window | 24 hours |
| Grouping | Store ID, product name, issue type |
| Eligible image statuses | Verified, No Image Required |
| Database | SQLite |

Repeated complaints from the same customer do not increase the distinct-customer count.

Rejected and Pending Review complaints are excluded from recurrence detection.

## 7. Supported Complaint Categories

- Expired
- Damaged
- Spoiled
- Wrong Item
- Missing Item

Missing Item complaints do not require a product photograph.

## 8. AI Model

Q-Trace AI uses the pretrained model:

`openai/clip-vit-base-patch32`

The model compares an uploaded photograph with two text descriptions:

- A photograph of the reported product.
- A photograph of an object unrelated to the reported product.

The resulting softmax score is used to assign an image relevance status.

The current project uses these manually configured thresholds:

| Match Score | Status |
|---|---|
| 0.75 and above | Verified |
| 0.25 and below | Rejected |
| Between 0.25 and 0.75 | Pending Review |

These scores represent relative similarity within the two-description comparison. They are not calibrated probabilities.

The model performs image-to-product relevance assessment. It does not independently establish whether a product is expired, damaged, spoiled, or authentic.

## 9. Project Structure

```text
Q-TRACE-AI/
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
│   │   ├── recurrence_detector.py
│   │   └── image_verifier.py
│   │
│   ├── utils/
│   │   └── __init__.py
│   │
│   ├── __init__.py
│   ├── main.py
│   └── dashboard.py
│
├── data/
│   ├── uploads/   # Created locally when needed
│   └── test_images/
│   
│
├── docs/
├── tests/
├── requirements.txt
└── README.md
```

## 10. Installation and Setup

### Prerequisites

- Windows 11
- Python 3.12
- Visual Studio Code
- Internet connection for the initial model download

### Step 1: Open the project

Open the project folder in Visual Studio Code.

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
pip install -r requirements.txt
```

The project uses CPU-based PyTorch. Install the compatible CPU version of PyTorch before running the application. Refer to the official PyTorch installation instructions for the appropriate command.

### Step 5: Start the backend

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

The backend will be available at:

`http://127.0.0.1:8000`

### Step 6: Start the dashboard

Open another PowerShell terminal, activate the virtual environment, and execute:

```powershell
python -m streamlit run app/dashboard.py
```

The Streamlit dashboard will open in the browser.

## 11. Database

The project uses SQLite for local data storage.

Two primary tables are maintained:

**Complaints**
- Customer information
- Store information
- Product name
- Complaint category
- Description
- Image path
- Image hash
- Image verification status
- Match score
- Submission timestamp

**Alerts**
- Store ID
- Product name
- Issue type
- Unique customer count
- Complaint threshold
- Time window
- Alert status
- Creation timestamp

## 12. Current System Limitations

- CLIP assesses image-to-product relevance rather than actual product condition.
- Image verification depends on manually configured thresholds.
- The system does not currently implement duplicate-image rejection.
- Product names are compared using exact text matching in recurrence detection.
- Alerts indicate recurring complaints requiring investigation; they do not establish that a product-quality defect has been confirmed.
- The application currently runs locally and uses CPU-based model inference.

## 13. Future Enhancements

Potential future improvements include:

- Product-name normalisation.
- More advanced image verification.
- Duplicate-image detection.
- Improved alert lifecycle management.
- Authentication and role-based access.
- Additional store-level analytics.
- Evaluation using a larger labelled image dataset.

## 14. Project Outcome

Q-Trace AI demonstrates how computer vision, backend APIs, database management, and recurrence analysis can be combined to identify patterns in customer product-quality complaints.

The system provides store-level alerts to help managers identify recurring issues that may require investigation.
