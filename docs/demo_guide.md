# Q-Trace AI: Project Demonstration Guide

## 1. Introduction

This guide describes the steps required to demonstrate Q-Trace AI during a project presentation.

The demonstration covers customer complaint submission, image verification using CLIP, recurrence detection, store manager alert generation, and analytics.

## 2. Prerequisites

Before starting the demonstration, ensure that:

- Python environment is activated.
- Project dependencies are installed.
- The local SQLite database is available.
- The CLIP model has been downloaded.
- The Streamlit dashboard and FastAPI backend can run locally.

The application uses CPU-based inference and does not require cloud services.

## 3. Starting the Application

### Step 1: Open the Project

Open the `Quality-Loop-AI` project folder in VS Code.

### Step 2: Activate the Virtual Environment

Open the VS Code terminal and execute:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Start the FastAPI Backend

Run:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Wait until the terminal displays:

`Application startup complete.`

### Step 4: Start the Streamlit Dashboard

Open a second VS Code terminal, activate the virtual environment if necessary, and execute:

```powershell
python -m streamlit run app/dashboard.py
```

The dashboard will open in the browser.

Keep both services running throughout the demonstration.

## 4. Demonstration 1: Complaint Submission

**Objective:** Demonstrate how customers submit product-quality complaints.

Steps:

1. Open the Streamlit dashboard.
2. Navigate to the complaint submission form.
3. Enter a customer ID.
4. Select a karma tier.
5. Enter a store ID.
6. Enter a product name.
7. Select an issue category.
8. Enter an optional description.
9. Upload an appropriate product image.
10. Submit the complaint.

**Expected demonstration result:**

The complaint is sent to FastAPI for processing and validation.

### Complaint Submission Form

![Complaint Submission Form](screenshots/01_complaint_submission_form.webp)

### Complaint Analysis Result

![Complaint Analysis Result](screenshots/02_complaint_analysis_result.webp)

## 5. Demonstration 2: AI Image Verification

**Objective:** Demonstrate CLIP-based image-product relevance verification.

Steps:

1. Submit a complaint with an appropriate product image.
2. Allow the CLIP model to process the image.
3. Observe the returned verification status.
4. Display the similarity-based score.
5. Review the verification result.

Possible results:

| Status | Meaning |
|---|---|
| Verified | Image is sufficiently relevant to the reported product |
| Pending Review | Image relevance is uncertain |
| Rejected | Image relevance is insufficient |

**Presentation explanation:**

The system uses a pretrained CLIP model to compare the uploaded image with text descriptions related to the reported product.

It evaluates image-product relevance rather than independently detecting physical product defects.

The similarity score is a relative comparison score, not a calibrated probability.

### Image Verification Distribution

![Image Verification Distribution](screenshots/06_image_verification_distribution.webp)

### Complaint History Verification

![Complaint History Verification](screenshots/09_complaint_history_verification.webp)

## 6. Demonstration 3: Recurring Complaint Detection

**Objective:** Demonstrate how the system identifies repeated complaints.

Use three distinct customer IDs.

For a clean demonstration, use a store and product combination that does not already have matching eligible complaints in the previous 24 hours.

Example test data:

| Customer ID | Store ID | Product | Issue |
|---|---|---|---|
| DEMO_001 | DEMO_STORE_01 | Bread | Damaged |
| DEMO_002 | DEMO_STORE_01 | Bread | Damaged |
| DEMO_003 | DEMO_STORE_01 | Bread | Damaged |

Steps:

1. Submit the first complaint using `DEMO_001`.
2. Submit the second complaint using `DEMO_002`.
3. Submit the third complaint using `DEMO_003`.
4. Use an appropriate image for each complaint.
5. Ensure each complaint receives the `Verified` status.
6. Observe the recurrence detection results.

**Expected result:**

The system counts three distinct customers reporting the same issue at the same store within 24 hours.

The recurrence threshold is reached.

### Recurrence Detection Result

![Recurrence Detection Result](screenshots/03_recurrence_detection_result.webp)

### Recurrence Below Threshold

![Recurrence Below Threshold](screenshots/11_recurrence_below_threshold.webp)

The below-threshold example demonstrates recurrence behavior before the required number of distinct customers is reached.

## 7. Demonstration 4: Alert Generation

**Objective:** Demonstrate automatic alert generation.

After the third eligible complaint:

1. Open the alerts section of the dashboard.
2. Locate the generated alert.
3. Show the associated store ID.
4. Show the product name.
5. Show the complaint issue.
6. Show the unique customer count.
7. Show the alert status.

**Expected alert details:**

| Field | Expected Value |
|---|---|
| Store ID | DEMO_STORE_01 |
| Product | Bread |
| Issue | Damaged |
| Unique Customers | 3 |
| Threshold | 3 |
| Alert Status | Requires investigation |

The alert indicates that a recurring product-quality issue requires further investigation.

### Store Manager Alerts

![Store Manager Alerts](screenshots/04_store_manager_alerts.webp)

### Recurrence Alert Generated

![Recurrence Alert Generated](screenshots/12_recurrence_alert_generated.webp)

## 8. Demonstration 5: Rejected Image

**Objective:** Demonstrate how irrelevant images are handled.

Steps:

1. Submit a complaint with an image unrelated to the reported product.
2. Allow CLIP to evaluate the image.
3. Observe the verification result.
4. Check the complaint history.

**Expected result:**

The complaint receives a `Rejected` status if its score is at or below the configured rejection threshold.

The complaint is saved in the database but excluded from recurrence detection.

Pending Review complaints are also excluded from recurrence detection.

## 9. Demonstration 6: Missing Item Complaint

**Objective:** Demonstrate complaint submission without an image.

Steps:

1. Select the Missing Item issue category.
2. Leave the image field empty.
3. Submit the complaint.
4. Observe the processing result.

**Expected result:**

The complaint is accepted and receives the status:

`No Image Required`

It is eligible for recurrence detection.

## 10. Analytics and Complaint History

The dashboard provides analytics and complaint history to help review reported issues and system activity.

### Complaint Analytics Overview

![Complaint Analytics Overview](screenshots/05_complaint_analytics_overview.webp)

### Issue Type Analytics

![Complaints by Issue Type](screenshots/10_complaints_by_issue_type.webp)

### Store Analytics

![Complaints by Store](screenshots/07_complaints_by_store.webp)

### Complaint History Details

![Complaint History Details](screenshots/08_complaint_history_details.webp)

## 11. Key Points to Explain During Presentation

### AI Component

- The project uses the pretrained CLIP model.
- CLIP evaluates image-product relevance.
- The model runs locally using PyTorch.
- The system does not require a paid cloud AI service.

### Recurrence Detection

- Complaints are grouped by store, product, and issue.
- Only eligible complaints are counted.
- Distinct customers are counted rather than total submissions.
- The recurrence window is 24 hours.
- The threshold is three distinct customers.

### Database

- SQLite stores complaint records and generated alerts.
- Complaint history is retained even when image verification fails.
- Rejected and Pending Review complaints are excluded from recurrence counting.

## 12. Important Demonstration Precautions

1. Start the FastAPI backend before submitting complaints.
2. Keep the Streamlit dashboard running.
3. Use distinct customer IDs for recurrence testing.
4. Use the same store ID, product name, and issue type for all three test complaints.
5. Use eligible image verification results.
6. Ensure the three complaints fall within the rolling 24-hour window.
7. Avoid using existing test data that could affect the demonstration count.
8. Allow sufficient time for the CLIP model to process images.
9. Do not delete or reset the SQLite database before the demonstration without first taking a backup.
10. Use a dedicated demo store ID to keep the demonstration separate from other test records.

## 13. Conclusion

The demonstration showcases the complete Q-Trace AI workflow, from customer complaint submission to AI-based image verification, recurrence detection, and store manager alert generation.

It demonstrates how multiple eligible complaints from distinct customers can trigger an alert when the configured threshold is reached.

The project provides a locally running approach to identifying potential recurring product-quality issues in quick-commerce stores.