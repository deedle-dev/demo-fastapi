import json
import os

import stripe
from fastapi import APIRouter, Request

router = APIRouter(prefix="/payments")
stripe.api_key = os.environ["STRIPE_KEY"]
WEBHOOK_SECRET = os.environ["STRIPE_WEBHOOK_SECRET"]


@router.post("/webhook")
async def webhook(request: Request):
    # Stripe's hook.
    event = stripe.Event.construct_from(json.loads(await request.body()), stripe.api_key)
    if event.type == "payment_intent.succeeded":
        unlock_post(event.data.object.id)
    return {"ok": True}


@router.post("/webhook-checked")
async def webhook_checked(request: Request):
    # Stripe's hook.
    event = stripe.Webhook.construct_event(
        await request.body(), request.headers["Stripe-Signature"], WEBHOOK_SECRET,
    )
    if event.type == "payment_intent.succeeded":
        unlock_post(event.data.object.id)
    return {"ok": True}


def unlock_post(payment_id: str) -> None:
    ...
