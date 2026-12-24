
import os
import json

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from src.services.deal_service import DealSyncService

load_dotenv()

app = FastAPI(
    title="Odoo Webhook Google Sheets",
    description="Receive Odoo CRM events and synchronize Deals",
    version="1.0.0"
)

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")


@app.get("/")
def root():
    return {
        "message": "Odoo Webhook API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "Odoo Webhook API"
    }


@app.post("/odoo/webhook/{secret}")
async def receive_odoo_webhook(secret: str, payload: dict):

    # 1. Validate webhook secret
    if not WEBHOOK_SECRET:
        raise HTTPException(
            status_code=500,
            detail="WEBHOOK_SECRET is not configured"
        )

    if secret != WEBHOOK_SECRET:
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook secret"
        )

    # 2. Extract Deal ID
    deal_id = payload.get("id")

    if deal_id is None:
        raise HTTPException(
            status_code=400,
            detail="Missing Deal ID in webhook payload"
        )

    try:
        deal_id = int(deal_id)

        if deal_id <= 0:
            raise ValueError()

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid Deal ID"
        )

    print("\n========== ODOO WEBHOOK RECEIVED ==========")
    print(json.dumps(payload, indent=4, ensure_ascii=False))

    # 3. Synchronize Deal
    try:
        service = DealSyncService()

        result = service.sync_deal(deal_id)

        return result

    except Exception as error:
        print(f"Webhook sync error: {error}")

        # Return 500 so the sender knows the sync failed.
        raise HTTPException(
            status_code=500,
            detail="Failed to synchronize Deal"
        )
