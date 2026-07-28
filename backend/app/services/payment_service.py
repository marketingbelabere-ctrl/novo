"""Payment service."""

import asyncio
import uuid
from app.repositories import payment_repo, user_repo, notification_repo
from app.services.external import send_email
import logging

logger = logging.getLogger(__name__)


def list_payments(user: dict) -> list[dict]:
    berezete_id = user["id"] if user.get("role") == "berezete" else None
    return payment_repo.list_payments(berezete_id)


def create_payment(data: dict) -> dict:
    record = payment_repo.create(data)
    berezete = user_repo.get_by_id(data["berezete_id"])
    if berezete:
        notification_repo.create({
            "berezete_id": data["berezete_id"],
            "title": "Pagamento recebido",
            "body": f"Você recebeu R$ {data['amount']:.2f} referente a {data['reference_month']}.",
        })
        asyncio.create_task(send_email(
            berezete["email"],
            "Pagamento recebido - Portal Berezetes",
            f"<div style='font-family:sans-serif'><h2>Olá {berezete['name']}!</h2><p>Você recebeu <b>R$ {data['amount']:.2f}</b> referente a {data['reference_month']}.</p><p>Acesse o Portal Berezetes para ver os detalhes.</p></div>",
        ))
    return record
