from typing import Any
import os
import httpx
from urllib.parse import quote
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8000")
DOCTOR_SERVICE_URL = os.getenv("DOCTOR_SERVICE_URL", "http://doctor-service:8000")
APPOINTMENT_SERVICE_URL = os.getenv("APPOINTMENT_SERVICE_URL", "http://appointment-service:8000")

app = FastAPI(title="ClinicCare API Gateway", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DoctorIn(BaseModel):
    specialty_id: int
    name: str
    title: str
    avatar_url: str
    room: str
    bio: str
    years_experience: int
    consultation_fee: float
    rating: float = 4.8
    available_days: str
    is_active: bool = True


class AppointmentIn(BaseModel):
    doctor_id: int
    appointment_date: str
    appointment_time: str
    patient_name: str
    patient_email: EmailStr
    phone: str
    symptoms: str


class AppointmentStatusIn(BaseModel):
    status: str = Field(pattern="^(pending|confirmed|completed|cancelled)$")
    admin_note: str = ""


async def relay(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    json: Any = None,
    params: dict[str, Any] | None = None,
) -> Any:
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.request(method, url, headers=headers, json=json, params=params)
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text
        raise HTTPException(status_code=response.status_code, detail=detail)
    if not response.content:
        return None
    return response.json()


async def current_user(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Authorization header")
    return await relay("GET", f"{AUTH_SERVICE_URL}/auth/verify", headers={"Authorization": authorization})


def user_headers(user: dict[str, Any]) -> dict[str, str]:
    return {
        "X-User-ID": str(user["id"]),
        "X-User-Email": str(user["email"]),
        "X-User-Role": str(user["role"]),
        "X-User-Full-Name": quote(str(user.get("full_name", "")), safe=""),
    }


def ensure_admin(user: dict[str, Any]) -> None:
    if user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")


@app.get("/health")
async def health() -> dict[str, Any]:
    services: dict[str, Any] = {}
    for name, url in {
        "auth": AUTH_SERVICE_URL,
        "doctor": DOCTOR_SERVICE_URL,
        "appointment": APPOINTMENT_SERVICE_URL,
    }.items():
        try:
            services[name] = await relay("GET", f"{url}/health")
        except HTTPException as exc:
            services[name] = {"status": "error", "detail": exc.detail}
    return {"status": "ok", "gateway": "api-gateway", "services": services}


@app.post("/api/auth/login")
async def login(request: Request) -> Any:
    return await relay("POST", f"{AUTH_SERVICE_URL}/auth/login", json=await request.json())


@app.post("/api/auth/register")
async def register(request: Request) -> Any:
    return await relay("POST", f"{AUTH_SERVICE_URL}/auth/register", json=await request.json())


@app.get("/api/auth/me")
async def me(user: dict[str, Any] = Depends(current_user)) -> dict[str, Any]:
    return user


@app.get("/api/admin/users")
async def admin_users(authorization: str | None = Header(default=None), user: dict[str, Any] = Depends(current_user)) -> Any:
    ensure_admin(user)
    return await relay("GET", f"{AUTH_SERVICE_URL}/auth/users", headers={"Authorization": authorization or ""})


@app.post("/api/admin/users")
async def admin_create_user(request: Request, authorization: str | None = Header(default=None), user: dict[str, Any] = Depends(current_user)) -> Any:
    ensure_admin(user)
    return await relay("POST", f"{AUTH_SERVICE_URL}/auth/users", headers={"Authorization": authorization or ""}, json=await request.json())


@app.get("/api/clinic/specialties")
async def specialties() -> Any:
    return await relay("GET", f"{DOCTOR_SERVICE_URL}/clinic/specialties")


@app.get("/api/clinic/doctors")
async def doctors(request: Request) -> Any:
    return await relay("GET", f"{DOCTOR_SERVICE_URL}/clinic/doctors", params=dict(request.query_params))


@app.get("/api/clinic/doctors/{doctor_id}")
async def doctor_detail(doctor_id: int) -> Any:
    return await relay("GET", f"{DOCTOR_SERVICE_URL}/clinic/doctors/{doctor_id}")


@app.post("/api/clinic/doctors")
async def create_doctor(payload: DoctorIn, user: dict[str, Any] = Depends(current_user)) -> Any:
    ensure_admin(user)
    return await relay("POST", f"{DOCTOR_SERVICE_URL}/clinic/doctors", headers=user_headers(user), json=payload.model_dump())


@app.put("/api/clinic/doctors/{doctor_id}")
async def update_doctor(doctor_id: int, request: Request, user: dict[str, Any] = Depends(current_user)) -> Any:
    ensure_admin(user)
    return await relay("PUT", f"{DOCTOR_SERVICE_URL}/clinic/doctors/{doctor_id}", headers=user_headers(user), json=await request.json())


@app.delete("/api/clinic/doctors/{doctor_id}")
async def delete_doctor(doctor_id: int, user: dict[str, Any] = Depends(current_user)) -> Any:
    ensure_admin(user)
    return await relay("DELETE", f"{DOCTOR_SERVICE_URL}/clinic/doctors/{doctor_id}", headers=user_headers(user))


@app.get("/api/appointments")
async def appointments(user: dict[str, Any] = Depends(current_user)) -> Any:
    return await relay("GET", f"{APPOINTMENT_SERVICE_URL}/appointments", headers=user_headers(user))


@app.post("/api/appointments")
async def create_appointment(payload: AppointmentIn, user: dict[str, Any] = Depends(current_user)) -> Any:
    return await relay("POST", f"{APPOINTMENT_SERVICE_URL}/appointments", headers=user_headers(user), json=payload.model_dump())


@app.get("/api/appointments/{appointment_id}")
async def appointment_detail(appointment_id: int, user: dict[str, Any] = Depends(current_user)) -> Any:
    return await relay("GET", f"{APPOINTMENT_SERVICE_URL}/appointments/{appointment_id}", headers=user_headers(user))


@app.patch("/api/appointments/{appointment_id}/status")
async def update_appointment_status(appointment_id: int, payload: AppointmentStatusIn, user: dict[str, Any] = Depends(current_user)) -> Any:
    ensure_admin(user)
    return await relay(
        "PATCH",
        f"{APPOINTMENT_SERVICE_URL}/appointments/{appointment_id}/status",
        headers=user_headers(user),
        json=payload.model_dump(),
    )


@app.get("/api/admin/stats")
async def admin_stats(authorization: str | None = Header(default=None), user: dict[str, Any] = Depends(current_user)) -> dict[str, Any]:
    ensure_admin(user)
    auth_stats = await relay("GET", f"{AUTH_SERVICE_URL}/auth/stats", headers={"Authorization": authorization or ""})
    doctor_stats = await relay("GET", f"{DOCTOR_SERVICE_URL}/clinic/stats")
    appointment_stats = await relay("GET", f"{APPOINTMENT_SERVICE_URL}/appointments/stats", headers=user_headers(user))
    return {**auth_stats, **doctor_stats, **appointment_stats}
