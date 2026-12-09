from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.database.database import (
    initialize_database,
    save_complaint
)

from app.modules.complaint_analyzer import process_complaint

from app.modules.recurrence_detector import (
    detect_recurring_complaint
)


# Initialize application
app = FastAPI(
    title="Q-Trace AI",
    description=(
        "Recurring Product Quality Issue Detection "
        "for Quick-Commerce Stores"
    ),
    version="1.0.0"
)


# Initialize database when application starts
@app.on_event("startup")
def startup():
    initialize_database()


# Customer complaint request
class ComplaintRequest(BaseModel):
    customer_id: str
    karma_tier: str
    store_id: str
    product_name: str
    issue_type: str
    description: Optional[str] = None
    image_path: Optional[str] = None


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Q-Trace AI",
        "status": "Application is running"
    }


# Submit customer complaint
@app.post("/complaints")
def submit_complaint(request: ComplaintRequest):

    try:
        # Step 1: Validate complaint and verify image
        complaint = process_complaint(
            customer_id=request.customer_id,
            karma_tier=request.karma_tier,
            store_id=request.store_id,
            product_name=request.product_name,
            issue_type=request.issue_type,
            image_path=request.image_path
        )

        # Step 2: Save complaint and AI verification results
        complaint_id = save_complaint(
            customer_id=complaint["customer_id"],
            karma_tier=complaint["karma_tier"],
            store_id=complaint["store_id"],
            product_name=complaint["product_name"],
            issue_type=complaint["issue_type"],
            description=request.description,
            image_path=complaint["image_path"],
            image_hash=complaint["image_hash"],
            image_status=complaint["image_status"],
            match_score=complaint["match_score"]
        )

        # Step 3: Check recurring complaints only for eligible reports
        if complaint["image_status"] in (
            "Verified",
            "No Image Required"
        ):
            detection = detect_recurring_complaint(
                store_id=complaint["store_id"],
                product_name=complaint["product_name"],
                issue_type=complaint["issue_type"]
            )

        else:
            detection = {
                "store_id": complaint["store_id"],
                "product_name": complaint["product_name"],
                "issue_type": complaint["issue_type"],
                "unique_customer_count": None,
                "threshold": 3,
                "time_window_hours": 24,
                "alert_generated": False,
                "message": (
                    "Complaint excluded from recurrence detection "
                    "because its image has not been verified."
                )
            }

        # Step 4: Return result
        return {
            "status": "Complaint submitted successfully",
            "complaint_id": complaint_id,
            "complaint": complaint,
            "recurrence_detection": detection
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )