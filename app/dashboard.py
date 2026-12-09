import uuid
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

from app.database.database import (
    initialize_database,
    get_all_complaints,
    get_all_alerts
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Q-Trace AI",
    page_icon="🔍",
    layout="wide"
)


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

UPLOAD_DIR = BASE_DIR / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

API_URL = "http://127.0.0.1:8000/complaints"

ISSUE_TYPES = [
    "Expired",
    "Damaged",
    "Spoiled",
    "Wrong Item",
    "Missing Item"
]

KARMA_TIERS = [
    "Gold",
    "Silver",
    "Bronze",
    "Iron"
]

initialize_database()


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("Q-Trace AI")

st.subheader(
    "AI-Powered Recurring Product Quality Issue Detection"
)

st.caption(
    "Detect recurring product-quality complaints "
    "across individual quick-commerce stores."
)

st.divider()


# --------------------------------------------------
# COMPLAINT SUBMISSION
# --------------------------------------------------

st.header("Submit a Customer Complaint")

with st.form("complaint_form"):

    col1, col2 = st.columns(2)

    with col1:
        customer_id = st.text_input(
            "Customer ID",
            placeholder="Example: CUST101"
        )

        karma_tier = st.selectbox(
            "Customer Karma Tier",
            KARMA_TIERS
        )

        store_id = st.text_input(
            "Store ID",
            placeholder="Example: STORE101"
        )

    with col2:
        product_name = st.text_input(
            "Product Name",
            placeholder="Example: Bread"
        )

        issue_type = st.selectbox(
            "Complaint Type",
            ISSUE_TYPES
        )

    description = st.text_area(
        "Complaint Description",
        placeholder="Describe the product-quality issue..."
    )

    uploaded_image = st.file_uploader(
        "Upload Product Photograph",
        type=["jpg", "jpeg", "png", "webp"],
        help=(
            "A photograph is required for all complaints "
            "except Missing Item."
        )
    )

    submitted = st.form_submit_button(
        "Submit Complaint",
        use_container_width=True
    )


    # --------------------------------------------------
    # PROCESS COMPLAINT
    # --------------------------------------------------

    if submitted:

        if not customer_id.strip():
            st.error("Please enter a Customer ID.")

        elif not store_id.strip():
            st.error("Please enter a Store ID.")

        elif not product_name.strip():
            st.error("Please enter a Product Name.")

        elif (
            issue_type != "Missing Item"
            and uploaded_image is None
        ):
            st.error(
                "A product photograph is required "
                "for this complaint."
            )

        else:

            try:

                image_path = None

                # Save uploaded photograph
                if uploaded_image is not None:

                    file_extension = Path(
                        uploaded_image.name
                    ).suffix.lower()

                    unique_filename = (
                        f"{uuid.uuid4().hex}{file_extension}"
                    )

                    image_path = UPLOAD_DIR / unique_filename

                    with open(image_path, "wb") as file:
                        file.write(
                            uploaded_image.getbuffer()
                        )

                complaint_data = {
                    "customer_id": customer_id.strip(),
                    "karma_tier": karma_tier,
                    "store_id": store_id.strip(),
                    "product_name": product_name.strip(),
                    "issue_type": issue_type,
                    "description": description.strip() or None,
                    "image_path": (
                        str(image_path)
                        if image_path
                        else None
                    )
                }

                with st.spinner(
                    "Analyzing complaint and verifying image..."
                ):

                    response = requests.post(
                        API_URL,
                        json=complaint_data,
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                st.success(
                    "Complaint submitted successfully!"
                )

                # Complaint result
                st.subheader("Complaint Analysis")

                complaint_result = result.get(
                    "complaint",
                    {}
                )

                image_status = complaint_result.get(
                    "image_status",
                    "Not Available"
                )

                match_score = complaint_result.get(
                    "match_score"
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Image Verification",
                        image_status
                    )

                with col2:
                    st.metric(
                        "Image Match Score",
                        (
                            f"{match_score:.4f}"
                            if match_score is not None
                            else "N/A"
                        )
                    )

                st.json(complaint_result)

                # Recurrence detection result
                st.subheader("Recurrence Detection")

                detection = result.get(
                    "recurrence_detection",
                    {}
                )

                if detection.get("alert_generated"):

                    st.warning(
                        "Recurring product-quality issue detected! "
                        "A new store manager alert has been generated."
                    )

                elif detection.get("alert_id"):

                    st.info(
                        "An existing store manager alert "
                        "has been updated."
                    )

                else:

                    st.info(
                        detection.get(
                            "message",
                            "Complaint recorded. No alert generated."
                        )
                    )

                st.json(detection)


            except requests.exceptions.Timeout:

                st.error(
                    "The analysis took too long. "
                    "Check whether the backend is still processing."
                )

            except requests.exceptions.ConnectionError:

                st.error(
                    "Unable to connect to the backend. "
                    "Check whether FastAPI is running."
                )

            except requests.exceptions.HTTPError as error:

                st.error(
                    f"The backend returned an error: {error}"
                )

                try:
                    st.json(response.json())
                except Exception:
                    pass

            except Exception as error:

                st.error(
                    f"An unexpected error occurred: {error}"
                )


st.divider()


# --------------------------------------------------
# STORE MANAGER ALERTS
# --------------------------------------------------

st.header("Store Manager Alerts")

alerts = get_all_alerts()

if alerts:

    alerts_df = pd.DataFrame(
        [dict(row) for row in alerts]
    )

    st.dataframe(
        alerts_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No recurring product-quality alerts "
        "have been generated yet."
    )


st.divider()


# --------------------------------------------------
# COMPLAINT ANALYTICS
# --------------------------------------------------

st.header("Complaint Analytics")

complaints = get_all_complaints()

if complaints:

    complaints_df = pd.DataFrame(
        [dict(row) for row in complaints]
    )

    total_complaints = len(complaints_df)

    verified_count = 0
    rejected_count = 0
    pending_count = 0
    no_image_count = 0

    if "image_status" in complaints_df.columns:

        verified_count = (
            complaints_df["image_status"] == "Verified"
        ).sum()

        rejected_count = (
            complaints_df["image_status"] == "Rejected"
        ).sum()

        pending_count = (
            complaints_df["image_status"] == "Pending Review"
        ).sum()

        no_image_count = (
            complaints_df["image_status"] == "No Image Required"
        ).sum()

    # Dashboard metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Complaints",
        total_complaints
    )

    col2.metric(
        "Verified Images",
        int(verified_count)
    )

    col3.metric(
        "Rejected Images",
        int(rejected_count)
    )

    col4.metric(
        "Pending Review",
        int(pending_count)
    )

    st.divider()

    # Image verification distribution
    if "image_status" in complaints_df.columns:

        st.subheader(
            "Image Verification Distribution"
        )

        image_counts = (
            complaints_df["image_status"]
            .value_counts()
            .reset_index()
        )

        image_counts.columns = [
            "Verification Status",
            "Count"
        ]

        st.bar_chart(
            image_counts.set_index(
                "Verification Status"
            )
        )

    # Complaint type distribution
    if "issue_type" in complaints_df.columns:

        st.subheader(
            "Complaints by Issue Type"
        )

        issue_counts = (
            complaints_df["issue_type"]
            .value_counts()
        )

        st.bar_chart(issue_counts)

    # Store-wise complaint distribution
    if "store_id" in complaints_df.columns:

        st.subheader(
            "Complaints by Store"
        )

        store_counts = (
            complaints_df["store_id"]
            .value_counts()
        )

        st.bar_chart(store_counts)

    st.divider()

    # Complete complaint history
    st.subheader("Complaint History")

    st.dataframe(
        complaints_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Total records stored in database: {total_complaints}"
    )

else:

    st.info(
        "No complaints have been submitted yet. "
        "Submit a complaint to view dashboard analytics."
    )


st.divider()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "Q-Trace AI | AI-Powered Recurring Product Quality "
    "Issue Detection for Quick-Commerce Stores"
)