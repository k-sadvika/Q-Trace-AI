from app.database.database import (
    get_unique_customer_count,
    save_alert,
    get_connection,
    update_alert_count
)


# Default detection settings
COMPLAINT_THRESHOLD = 3
TIME_WINDOW_HOURS = 24


def get_existing_alert(
    store_id,
    product_name,
    issue_type,
    time_window_hours
):
    """Find an existing alert for the same issue."""

    conn = get_connection()

    existing_alert = conn.execute("""
        SELECT id
        FROM alerts
        WHERE store_id = ?
          AND product_name = ?
          AND issue_type = ?
          AND created_at >= datetime('now', ?)
        LIMIT 1
    """, (
        store_id,
        product_name,
        issue_type,
        f"-{time_window_hours} hours"
    )).fetchone()

    conn.close()

    return existing_alert


def detect_recurring_complaint(
    store_id,
    product_name,
    issue_type,
    threshold=COMPLAINT_THRESHOLD,
    time_window_hours=TIME_WINDOW_HOURS
):
    """
    Detect recurring product-quality complaints
    based on unique customers at an individual store.

    Generates a new alert when the threshold is reached.
    Updates an existing alert when more complaints arrive.
    """

    # Step 1: Count eligible unique customers
    customer_count = get_unique_customer_count(
        store_id,
        product_name,
        issue_type,
        time_window_hours
    )

    result = {
        "store_id": store_id,
        "product_name": product_name,
        "issue_type": issue_type,
        "unique_customer_count": customer_count,
        "threshold": threshold,
        "time_window_hours": time_window_hours,
        "alert_generated": False,
        "message": "Complaint frequency is below the alert threshold."
    }

    # Step 2: Check whether the threshold has been reached
    if customer_count < threshold:
        return result

    # Step 3: Check for an existing alert
    existing_alert = get_existing_alert(
        store_id,
        product_name,
        issue_type,
        time_window_hours
    )

    # Step 4: Update an existing alert instead of creating a duplicate
    if existing_alert is not None:

        alert_id = existing_alert["id"]

        update_alert_count(
            alert_id,
            customer_count
        )

        result["alert_id"] = alert_id
        result["message"] = (
            "Existing alert updated with the latest "
            "unique customer count."
        )

        return result

    # Step 5: Create a new alert
    alert_id = save_alert(
        store_id,
        product_name,
        issue_type,
        customer_count,
        threshold,
        time_window_hours
    )

    result["alert_generated"] = True
    result["alert_id"] = alert_id
    result["message"] = (
        "Recurring product-quality issue detected. "
        "Store manager alert generated."
    )

    return result