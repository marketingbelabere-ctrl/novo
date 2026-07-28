"""Notification service."""

import asyncio
from app.repositories import notification_repo, user_repo
from app.services.external import send_email


def list_notifications(user: dict) -> list[dict]:
    if user.get("role") == "admin":
        return notification_repo.list_all()
    return notification_repo.list_for_user(user["id"])


def mark_read(notification_id: str) -> dict:
    notification_repo.mark_read(notification_id)
    return {"ok": True}


def send_notification(target: str, title: str, body: str, send_email_flag: bool = False) -> dict:
    targets: list[dict] = []
    if target == "all":
        targets = user_repo.list_active_berezetes()
    else:
        u = user_repo.get_by_id(target)
        if u:
            targets = [u]

    for t in targets:
        notification_repo.create({
            "berezete_id": t["id"],
            "title": title,
            "body": body,
        })
        if send_email_flag:
            asyncio.create_task(send_email(
                t["email"], title,
                f"<div style='font-family:sans-serif'><h2>{title}</h2><p>{body}</p></div>",
            ))
    return {"ok": True, "sent": len(targets)}
