from __future__ import annotations

from datetime import datetime
from typing import Any

import requests
from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

API_BASE_URL = "http://localhost:8000"
BACKEND_UNAVAILABLE_MESSAGE = (
    "Backend is not available. Start it with docker compose up --build."
)
HEALTH_TIMEOUT_SECONDS = 5
REQUEST_TIMEOUT_SECONDS = 20
AI_TIMEOUT_SECONDS = 90
TIMEOUT_MESSAGE = (
    "Request timed out. Backend may still be running, but the service is slow."
)

EQUIPMENT_STATUSES = ("available", "unavailable", "under_maintenance")
BOOKING_STATUSES = ("pending", "approved", "rejected", "completed", "canceled")
USER_ROLES = ("student", "researcher", "lab_admin")
NOTIFICATION_TYPES = (
    "booking_created",
    "booking_approved",
    "booking_rejected",
    "booking_canceled",
    "booking_reminder",
)
NOTIFICATION_STATUSES = ("pending", "sent", "failed")

app = FastAPI(title="AI-Powered Lab Equipment Booking Marketplace Frontend")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def api_request(
    method: str,
    path: str,
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
) -> tuple[Any | None, str | None, int | None]:
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(
            method,
            url,
            json=payload,
            headers=headers,
            params=_clean_params(params),
            timeout=timeout,
        )
    except requests.exceptions.Timeout:
        return None, f"{TIMEOUT_MESSAGE} (timeout={timeout}s)", None
    except requests.exceptions.RequestException as exc:
        return None, f"{BACKEND_UNAVAILABLE_MESSAGE} ({exc})", None

    try:
        data: Any = response.json()
    except ValueError:
        data = response.text

    if response.ok:
        return data, None, response.status_code

    return None, _format_api_error(response.status_code, data), response.status_code


def get_api(
    path: str,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
) -> tuple[Any | None, str | None, int | None]:
    return api_request("GET", path, headers=headers, params=params, timeout=timeout)


def post_api(
    path: str,
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
) -> tuple[Any | None, str | None, int | None]:
    return api_request(
        "POST",
        path,
        payload=payload,
        headers=headers,
        params=params,
        timeout=timeout,
    )


def patch_api(
    path: str,
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
) -> tuple[Any | None, str | None, int | None]:
    return api_request(
        "PATCH",
        path,
        payload=payload,
        headers=headers,
        params=params,
        timeout=timeout,
    )


def delete_api(
    path: str,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
) -> tuple[Any | None, str | None, int | None]:
    return api_request("DELETE", path, headers=headers, params=params, timeout=timeout)


def _clean_params(params: dict[str, Any] | None) -> dict[str, Any] | None:
    if not params:
        return None
    cleaned = {key: value for key, value in params.items() if value not in (None, "")}
    return cleaned or None


def _format_api_error(status_code: int, data: Any) -> str:
    if isinstance(data, dict):
        detail = data.get("detail", data)
    else:
        detail = data
    return f"Request failed with status {status_code}: {detail}"


def _redirect(path: str, message: str, extra_params: dict[str, Any] | None = None) -> RedirectResponse:
    params = {"message": message}
    if extra_params:
        params.update({key: value for key, value in extra_params.items() if value not in (None, "")})
    query = requests.compat.urlencode(params)
    return RedirectResponse(f"{path}?{query}", status_code=303)


def _optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _token_preview(token: str | None) -> str | None:
    if not token:
        return None
    return f"{token[:20]}..."


def _auth_headers(token: str | None) -> dict[str, str] | None:
    if not token:
        return None
    return {"Authorization": f"Bearer {token}"}


def to_utc_iso(value: str) -> str:
    if not value:
        return value
    parsed = datetime.fromisoformat(value)
    return parsed.strftime("%Y-%m-%dT%H:%M:%SZ")


def page_context(request: Request, active_page: str) -> dict[str, Any]:
    token = request.cookies.get("access_token")
    return {
        "request": request,
        "active_page": active_page,
        "api_base_url": API_BASE_URL,
        "message": request.query_params.get("message"),
        "token_preview": _token_preview(token),
        "has_token": bool(token),
    }


@app.get("/ping")
def ping() -> dict[str, str]:
    return {"status": "ok", "service": "frontend"}


@app.get("/")
def index(request: Request):
    health, health_error, _ = get_api("/health", timeout=HEALTH_TIMEOUT_SECONDS)
    context = page_context(request, "home")
    context.update(
        {
            "health": health,
            "health_error": health_error,
            "services": [
                ("api-gateway", "8000", "Routes browser requests to backend services."),
                ("user-service", "8001", "Users, passwords, JWT login, current profile."),
                ("equipment-service", "8002", "Equipment catalog CRUD, search, and filters."),
                ("booking-service", "8003", "Booking requests, conflicts, admin workflow."),
                ("ai-assistant-service", "8004", "Local Markdown knowledge-base assistant."),
                ("notification-service", "8005", "Notification records and delivery status."),
            ],
        }
    )
    return templates.TemplateResponse(request=request, name="index.html", context=context)


@app.get("/auth")
def auth_page(request: Request):
    current_user = None
    current_user_error = None
    if request.query_params.get("show_current") == "1":
        current_user, current_user_error, _ = get_api(
            "/api/users/me",
            headers=_auth_headers(request.cookies.get("access_token")),
        )

    context = page_context(request, "auth")
    context.update(
        {
            "roles": USER_ROLES,
            "current_user": current_user if isinstance(current_user, dict) else None,
            "current_user_error": current_user_error,
        }
    )
    return templates.TemplateResponse(request=request, name="auth.html", context=context)


@app.post("/auth/register")
def register_user(
    full_name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form("student"),
):
    _, error, _ = post_api(
        "/api/auth/register",
        {
            "full_name": full_name,
            "email": email,
            "password": password,
            "role": role,
        },
    )
    if error:
        return _redirect("/auth", error)
    return _redirect("/auth", "User registered successfully.")


@app.post("/auth/login")
def login_user(email: str = Form(...), password: str = Form(...)):
    data, error, _ = post_api("/api/auth/login", {"email": email, "password": password})
    if error or not isinstance(data, dict) or not data.get("access_token"):
        return _redirect("/auth", error or "Login response did not include an access token.")

    response = _redirect("/auth", "Logged in successfully.", {"show_current": "1"})
    response.set_cookie(
        key="access_token",
        value=data["access_token"],
        httponly=True,
        samesite="lax",
        max_age=60 * 60,
    )
    return response


@app.post("/auth/current")
def load_current_user():
    return RedirectResponse("/auth?show_current=1", status_code=303)


@app.post("/auth/logout")
def logout_user():
    response = _redirect("/auth", "Logged out.")
    response.delete_cookie("access_token")
    return response


@app.get("/equipment")
def equipment_page(
    request: Request,
    category: str | None = None,
    status: str | None = None,
    q: str | None = None,
):
    params = {"category": category, "status": status, "limit": 50, "offset": 0}
    if q:
        equipment, error, _ = get_api("/api/equipment/search", params={"q": q})
    else:
        equipment, error, _ = get_api("/api/equipment", params=params)

    context = page_context(request, "equipment")
    context.update(
        {
            "equipment": equipment if isinstance(equipment, list) else [],
            "error": error,
            "statuses": EQUIPMENT_STATUSES,
            "selected_category": category or "",
            "selected_status": status or "",
            "search_query": q or "",
        }
    )
    return templates.TemplateResponse(request=request, name="equipment.html", context=context)


@app.post("/equipment")
def create_equipment(
    name: str = Form(...),
    category: str = Form(...),
    description: str = Form(...),
    image_url: str = Form(""),
    status: str = Form("available"),
    location: str = Form(""),
    usage_rules: str = Form(""),
):
    payload = {
        "name": name,
        "category": category,
        "description": description,
        "image_url": _optional_text(image_url),
        "status": status,
        "location": _optional_text(location),
        "usage_rules": _optional_text(usage_rules),
    }
    _, error, _ = post_api("/api/equipment", payload)
    if error:
        return _redirect("/equipment", error)
    return _redirect("/equipment", "Equipment created.")


@app.post("/equipment/{equipment_id}/update")
def update_equipment(
    equipment_id: int,
    name: str = Form(""),
    category: str = Form(""),
    description: str = Form(""),
    image_url: str = Form(""),
    status: str = Form(""),
    location: str = Form(""),
    usage_rules: str = Form(""),
):
    payload = {
        key: value
        for key, value in {
            "name": _optional_text(name),
            "category": _optional_text(category),
            "description": _optional_text(description),
            "image_url": _optional_text(image_url),
            "status": _optional_text(status),
            "location": _optional_text(location),
            "usage_rules": _optional_text(usage_rules),
        }.items()
        if value is not None
    }
    if not payload:
        return _redirect("/equipment", "No equipment changes submitted.")

    _, error, _ = patch_api(f"/api/equipment/{equipment_id}", payload)
    if error:
        return _redirect("/equipment", error)
    return _redirect("/equipment", f"Equipment {equipment_id} updated.")


@app.post("/equipment/{equipment_id}/delete")
def delete_equipment(equipment_id: int):
    _, error, _ = delete_api(f"/api/equipment/{equipment_id}")
    if error:
        return _redirect("/equipment", error)
    return _redirect("/equipment", f"Equipment {equipment_id} deleted.")


@app.get("/bookings")
def bookings_page(
    request: Request,
    user_id: int | None = None,
    equipment_id: int | None = None,
    status: str | None = None,
):
    bookings, error, _ = get_api(
        "/api/bookings",
        params={
            "user_id": user_id,
            "equipment_id": equipment_id,
            "status": status,
            "limit": 50,
            "offset": 0,
        },
    )
    context = page_context(request, "bookings")
    context.update(
        {
            "bookings": bookings if isinstance(bookings, list) else [],
            "error": error,
            "statuses": BOOKING_STATUSES,
            "selected_user_id": user_id or "",
            "selected_equipment_id": equipment_id or "",
            "selected_status": status or "",
        }
    )
    return templates.TemplateResponse(request=request, name="bookings.html", context=context)


@app.post("/bookings")
def create_booking(
    user_id: int = Form(...),
    equipment_id: int = Form(...),
    start_time: str = Form(...),
    end_time: str = Form(...),
    purpose: str = Form(""),
):
    try:
        payload = {
            "user_id": user_id,
            "equipment_id": equipment_id,
            "start_time": to_utc_iso(start_time),
            "end_time": to_utc_iso(end_time),
            "purpose": _optional_text(purpose),
        }
    except ValueError as exc:
        return _redirect("/bookings", f"Invalid date/time: {exc}")

    _, error, status_code = post_api("/api/bookings", payload)
    if error:
        if status_code == 409:
            error = f"Conflict: {error}"
        return _redirect("/bookings", error)
    return _redirect("/bookings", "Booking created as pending.")


@app.post("/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int):
    _, error, _ = patch_api(
        f"/api/bookings/{booking_id}/cancel",
        {"admin_comment": "Canceled from frontend demo."},
    )
    if error:
        return _redirect("/bookings", error)
    return _redirect("/bookings", f"Booking {booking_id} canceled.")


@app.get("/admin/bookings")
def admin_bookings_page(request: Request, status: str | None = None):
    bookings, error, _ = get_api(
        "/api/bookings",
        params={"status": status, "limit": 50, "offset": 0},
    )
    context = page_context(request, "admin_bookings")
    context.update(
        {
            "bookings": bookings if isinstance(bookings, list) else [],
            "error": error,
            "statuses": BOOKING_STATUSES,
            "selected_status": status or "",
        }
    )
    return templates.TemplateResponse(request=request, name="admin_bookings.html", context=context)


@app.post("/admin/bookings/{booking_id}/approve")
def approve_booking(booking_id: int, admin_comment: str = Form("")):
    _, error, _ = patch_api(
        f"/api/admin/bookings/{booking_id}/approve",
        {"admin_comment": _optional_text(admin_comment)},
    )
    if error:
        return _redirect("/admin/bookings", error)
    return _redirect("/admin/bookings", f"Booking {booking_id} approved.")


@app.post("/admin/bookings/{booking_id}/reject")
def reject_booking(booking_id: int, admin_comment: str = Form("")):
    _, error, _ = patch_api(
        f"/api/admin/bookings/{booking_id}/reject",
        {"admin_comment": _optional_text(admin_comment)},
    )
    if error:
        return _redirect("/admin/bookings", error)
    return _redirect("/admin/bookings", f"Booking {booking_id} rejected.")


@app.post("/admin/bookings/{booking_id}/complete")
def complete_booking(booking_id: int, admin_comment: str = Form("")):
    _, error, _ = patch_api(
        f"/api/admin/bookings/{booking_id}/complete",
        {"admin_comment": _optional_text(admin_comment)},
    )
    if error:
        return _redirect("/admin/bookings", error)
    return _redirect("/admin/bookings", f"Booking {booking_id} completed.")


@app.get("/assistant")
def assistant_page(request: Request):
    history, history_error, _ = get_api("/api/ai/history", timeout=AI_TIMEOUT_SECONDS)
    context = page_context(request, "assistant")
    context.update(
        {
            "response": None,
            "sources": [],
            "error": history_error,
            "history": history if isinstance(history, list) else [],
            "message_text": "What are the booking rules?",
            "user_id": 1,
        }
    )
    return templates.TemplateResponse(request=request, name="assistant.html", context=context)


@app.post("/assistant")
def ask_assistant(
    request: Request,
    user_id: int = Form(1),
    message: str = Form(...),
):
    data, error, _ = post_api(
        "/api/ai/chat",
        {"user_id": user_id, "message": message},
        timeout=AI_TIMEOUT_SECONDS,
    )
    history, history_error, _ = get_api("/api/ai/history", timeout=AI_TIMEOUT_SECONDS)
    context = page_context(request, "assistant")
    context.update(
        {
            "response": data.get("response") if isinstance(data, dict) else None,
            "sources": data.get("sources", []) if isinstance(data, dict) else [],
            "error": error or history_error,
            "history": history if isinstance(history, list) else [],
            "message_text": message,
            "user_id": user_id,
        }
    )
    return templates.TemplateResponse(request=request, name="assistant.html", context=context)


@app.get("/notifications")
def notifications_page(request: Request, user_id: int | None = None, notification_id: int | None = None):
    notifications: list[dict[str, Any]] = []
    notification = None
    error = None
    if user_id is not None:
        data, error, _ = get_api(f"/api/notifications/user/{user_id}", params={"limit": 50, "offset": 0})
        if isinstance(data, list):
            notifications = data
    if notification_id is not None:
        data, lookup_error, _ = get_api(f"/api/notifications/{notification_id}")
        if isinstance(data, dict):
            notification = data
        error = error or lookup_error

    context = page_context(request, "notifications")
    context.update(
        {
            "notifications": notifications,
            "notification": notification,
            "error": error,
            "selected_user_id": user_id or 1,
            "selected_notification_id": notification_id or "",
            "types": NOTIFICATION_TYPES,
            "statuses": NOTIFICATION_STATUSES,
        }
    )
    return templates.TemplateResponse(request=request, name="notifications.html", context=context)


@app.post("/notifications")
def create_notification(
    user_id: int = Form(...),
    booking_id: int = Form(0),
    type: str = Form("booking_created"),
    recipient_email: str = Form(...),
    subject: str = Form(...),
    body: str = Form(...),
):
    payload = {
        "user_id": user_id,
        "booking_id": booking_id or None,
        "type": type,
        "recipient_email": recipient_email,
        "subject": subject,
        "body": body,
    }
    _, error, _ = post_api("/api/notifications/send", payload)
    if error:
        return _redirect("/notifications", error, {"user_id": user_id})
    return _redirect("/notifications", "Notification record created.", {"user_id": user_id})


@app.post("/notifications/{notification_id}/status")
def update_notification_status(
    notification_id: int,
    status: str = Form(...),
    user_id: int = Form(0),
):
    _, error, _ = patch_api(f"/api/notifications/{notification_id}/status", {"status": status})
    params = {"user_id": user_id or None, "notification_id": notification_id}
    if error:
        return _redirect("/notifications", error, params)
    return _redirect("/notifications", f"Notification {notification_id} marked {status}.", params)
