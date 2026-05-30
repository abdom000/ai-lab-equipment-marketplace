from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Request, Response, status

router = APIRouter(prefix="/api", tags=["proxy"])
PROXY_TIMEOUT_SECONDS = 90.0

ROUTE_TARGETS = {
    "auth": ("http://user-service:8001", "auth"),
    "users": ("http://user-service:8001", "users"),
    "equipment": ("http://equipment-service:8002", "equipment"),
    "bookings": ("http://booking-service:8003", "bookings"),
    "admin/bookings": ("http://booking-service:8003", "admin/bookings"),
    "ai": ("http://ai-assistant-service:8004", "ai"),
    "notifications": ("http://notification-service:8005", "notifications"),
}


@router.api_route(
    "/auth",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
@router.api_route(
    "/auth/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
async def proxy_auth(request: Request, path: str = "") -> Response:
    return await _proxy_request("auth", path, request)


@router.api_route(
    "/users",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
@router.api_route(
    "/users/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
async def proxy_users(request: Request, path: str = "") -> Response:
    return await _proxy_request("users", path, request)


@router.api_route(
    "/equipment",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
@router.api_route(
    "/equipment/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
async def proxy_equipment(request: Request, path: str = "") -> Response:
    return await _proxy_request("equipment", path, request)


@router.api_route(
    "/bookings",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
@router.api_route(
    "/bookings/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
async def proxy_bookings(request: Request, path: str = "") -> Response:
    return await _proxy_request("bookings", path, request)


@router.api_route(
    "/admin/bookings",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
@router.api_route(
    "/admin/bookings/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
async def proxy_admin_bookings(request: Request, path: str = "") -> Response:
    return await _proxy_request("admin/bookings", path, request)


@router.api_route(
    "/ai",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
@router.api_route(
    "/ai/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
async def proxy_ai(request: Request, path: str = "") -> Response:
    return await _proxy_request("ai", path, request)


@router.api_route(
    "/notifications",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
@router.api_route(
    "/notifications/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"],
)
async def proxy_notifications(request: Request, path: str = "") -> Response:
    return await _proxy_request("notifications", path, request)


async def _proxy_request(route_key: str, path: str, request: Request) -> Response:
    base_url, downstream_prefix = ROUTE_TARGETS[route_key]
    downstream_path = _join_paths(downstream_prefix, path)
    downstream_url = f"{base_url}/{downstream_path}"

    headers = _forward_headers(request)
    json_body = await _read_json_body(request)

    try:
        async with httpx.AsyncClient(timeout=PROXY_TIMEOUT_SECONDS) as client:
            request_kwargs: dict[str, Any] = {
                "method": request.method,
                "url": downstream_url,
                "params": request.query_params,
                "headers": headers,
            }
            if json_body is not None:
                request_kwargs["json"] = json_body

            downstream_response = await client.request(
                **request_kwargs,
            )
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail={
                "status": "error",
                "message": "Downstream service timed out.",
                "service": base_url,
                "timeout_seconds": PROXY_TIMEOUT_SECONDS,
            },
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "error",
                "message": "Downstream service is unreachable.",
                "service": base_url,
                "error": str(exc),
            },
        ) from exc

    return Response(
        content=downstream_response.content,
        status_code=downstream_response.status_code,
        media_type=downstream_response.headers.get("content-type", "application/json"),
    )


def _join_paths(prefix: str, path: str) -> str:
    if not path:
        return prefix

    return f"{prefix}/{path}"


def _forward_headers(request: Request) -> dict[str, str]:
    headers: dict[str, str] = {}
    authorization = request.headers.get("authorization")
    content_type = request.headers.get("content-type")

    if authorization:
        headers["authorization"] = authorization
    if content_type:
        headers["content-type"] = content_type

    return headers


async def _read_json_body(request: Request) -> Any:
    if request.method in {"GET", "DELETE"}:
        return None

    if not request.headers.get("content-type", "").startswith("application/json"):
        return None

    body = await request.body()
    if not body:
        return None

    return await request.json()
