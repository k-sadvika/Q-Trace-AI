# Q-Trace AI: Testing Documentation

## 1. Introduction

Testing is performed to verify that Q-Trace AI processes customer complaints correctly, validates uploaded images, performs AI-based image verification, detects recurring complaints, and generates alerts.

The testing process focuses on the application's main modules:

- Complaint validation
- Customer karma-tier validation
- Image file validation
- CLIP-based image verification
- Complaint database storage
- Recurrence detection
- Alert generation
- Dashboard result display

## 2. Testing Environment

| Component | Configuration |
|---|---|
| Operating System | Windows 11 |
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| Frontend Framework | Streamlit |
| AI Model | CLIP |
| Deep Learning Framework | PyTorch |
| Database | SQLite |
| Model Execution | CPU |
| Database File | data/q_trace.db |

The application was tested locally without cloud infrastructure.

## 3. Testing Approach

The application was evaluated using controlled complaint submissions and code-level validation reviews. Different customer IDs, store IDs, products, issue categories, and image inputs were used to examine the application's behaviour.

The tests focused on:

1. Valid and invalid complaint information.
2. Valid and invalid image submissions.
3. Image verification outcomes.
4. Recurrence detection using distinct customer IDs.
5. Exclusion of Rejected and Pending Review complaints from recurrence detection.
6. Handling of complaints that do not require images.
7. Alert generation when the complaint threshold is reached.

## 4. Functional Test Cases

### Test Case 1: Complaint Submission with Valid Information

**Objective:** Verify that the application accepts a complaint containing valid customer, store, product, and issue information.

**Input:** Valid complaint details with an appropriate image.

**Expected Result:** The complaint should pass validation and proceed to image verification.

**Observed Result:** The complaint was processed successfully.

**Status:** Passed.

### Test Case 2: Karma Tier Validation

**Objective:** Verify that the system accepts only supported customer karma tiers.

**Supported values:**
- Gold
- Silver
- Bronze
- Iron

**Expected Result:** Supported values should be accepted, while invalid values should be rejected.

**Observed Result:** Karma-tier validation was implemented and reviewed.

**Status:** Validation logic reviewed.

### Test Case 3: Complaint Issue-Type Validation

**Objective:** Verify that the system accepts only supported complaint categories.

**Supported values:**
- Expired
- Damaged
- Spoiled
- Wrong Item
- Missing Item

**Expected Result:** Invalid issue categories should be rejected.

**Observed Result:** Issue-type validation was implemented and reviewed.

**Status:** Validation logic reviewed.

### Test Case 4: Image File Validation

**Objective:** Verify that uploaded images satisfy the application's file validation rules.

**Supported formats:**
- JPG
- JPEG
- PNG
- WEBP

**Expected Result:** Valid image files should pass validation. Invalid or unsupported files should be rejected.

**Observed Result:** Image extension, file existence, file content, and image data checks were implemented.

**Status:** Validation logic reviewed.

### Test Case 5: CLIP Image Verification

**Objective:** Verify that the CLIP model evaluates the relevance of an uploaded image to the reported product.

**Expected Result:** The model should assign a verification status based on its similarity-based score.

**Verification rules:**

| Score | Expected Status |
|---|---|
| ≥ 0.75 | Verified |
| > 0.25 and < 0.75 | Pending Review |
| ≤ 0.25 | Rejected |

**Observed Result:** The model successfully processed test images and returned verification scores and statuses.

Example results included:

- A bread-related test image received a Verified status.
- A coding screenshot submitted as a product image received a Rejected status with a score of 0.2248.

**Status:** Passed.

### Test Case 6: Recurrence Detection with Three Distinct Customers

**Objective:** Verify that the system generates an alert when three distinct customers report the same product issue at the same store within 24 hours.

**Test Data:**

| Complaint ID | Customer ID | Store ID | Product | Issue |
|---|---|---|---|---|
| VERIFY_001 | Customer 1 | VERIFY_STORE_777 | Bread | Damaged |
| VERIFY_002 | Customer 2 | VERIFY_STORE_777 | Bread | Damaged |
| VERIFY_003 | Customer 3 | VERIFY_STORE_777 | Bread | Damaged |

All three complaints had Verified image statuses.

**Expected Result:** The recurrence detector should count three distinct customers and generate an alert.

**Observed Result:**

- Unique customer count: 3
- Threshold: 3
- Alert status: Requires investigation

The alert was successfully generated.

**Status:** Passed.

### Test Case 7: Duplicate Complaint from the Same Customer

**Objective:** Verify that repeated submissions from the same customer do not increase the distinct customer count.

**Test Input:** The same customer submits more than one complaint for the same store, product, and issue.

**Expected Result:** The customer should be counted only once.

**Observed Result:** The database query uses `COUNT(DISTINCT customer_id)`, preventing repeated submissions from increasing the unique customer count.

**Status:** Passed.

### Test Case 8: Rejected Image Exclusion

**Objective:** Verify that complaints with rejected images are excluded from recurrence detection.

**Test Input:** A complaint containing an image unrelated to the reported product.

**Observed Result:**

- Complaint ID: VERIFY_004
- Image: Coding screenshot
- Verification score: 0.2248
- Verification status: Rejected

The complaint was saved in the database but excluded from recurrence counting.

**Status:** Passed.

### Test Case 9: Missing Item Complaint Without an Image

**Objective:** Verify that Missing Item complaints can be submitted without an image.

**Test Input:**

- Complaint ID: VERIFY_005
- Issue type: Missing Item
- Image: Not provided

**Expected Result:** The complaint should be accepted without image verification and assigned the status `No Image Required`.

**Observed Result:** The complaint was successfully accepted and assigned the expected status.

It was eligible for recurrence detection under the Missing Item category.

**Status:** Passed.

### Test Case 10: Product-Name Capitalization Difference

**Objective:** Examine recurrence detection when the same product name is submitted using different capitalization.

**Test Input:**

- Existing product name: Bread
- New product name: BREAD

**Observed Result:** The recurrence count was 1 because SQLite's exact text comparison treated the differently capitalized product names as separate values.

**Status:** Limitation identified.

**Recommendation:** Implement product-name normalization or case-insensitive matching in a future enhancement.

## 5. Backend Testing

The FastAPI backend was started using:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

**Observed Result:**

- Application startup completed successfully.
- The root endpoint returned HTTP status `200 OK`.
- The backend was able to receive requests.

**Status:** Passed.

## 6. Dashboard Testing

The Streamlit dashboard was tested to verify:

- Complaint form availability.
- Customer and store information input.
- Product and issue selection.
- Image upload functionality.
- Complaint-processing result display.
- Alert display.
- Complaint history and analytics.

A dashboard result-display issue involving `st.rerun()` was corrected during development.

**Status:** Tested.

## 7. Test Results Summary

| Test Case | Description | Result |
|---|---|---|
| 1 | Valid complaint submission | Passed |
| 2 | Karma-tier validation | Logic reviewed |
| 3 | Issue-type validation | Logic reviewed |
| 4 | Image file validation | Logic reviewed |
| 5 | CLIP image verification | Passed |
| 6 | Three-customer recurrence detection | Passed |
| 7 | Duplicate customer counting | Passed |
| 8 | Rejected image exclusion | Passed |
| 9 | Missing Item without image | Passed |
| 10 | Product capitalization difference | Limitation identified |
| 11 | FastAPI backend startup | Passed |
| 12 | Streamlit dashboard | Tested |

## 8. Known Testing Limitations

The following limitations were identified:

1. Product names are currently compared using exact text matching.
2. Duplicate image hashes are calculated but are not used to reject repeated uploads.
3. CLIP verification evaluates image-product relevance, not actual product damage or expiry.
4. CPU-based model inference can increase image-processing time.
5. Additional testing with larger datasets is required to evaluate performance under heavy workloads.

## 9. Conclusion

Testing confirmed that the main Q-Trace AI workflow operates as intended.

The application successfully processes complaints, performs CLIP-based image relevance verification, stores complaint records, counts distinct customers, and generates alerts when the configured threshold is reached. Testing and implementation review also confirmed the exclusion of Rejected and Pending Review complaints from recurrence detection.

The tests also identified areas for future improvement, particularly product-name normalization and duplicate-image handling.

Overall, the testing process demonstrates the functionality of the implemented complaint-processing and recurring product-quality issue detection system.