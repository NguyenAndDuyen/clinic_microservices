import httpx
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session
from .config import settings
from .db import Base, engine, get_db, wait_for_db
from .deps import CurrentUser, get_current_user, require_admin
from .models import Appointment
from .schemas import AppointmentCreate, AppointmentPublic, AppointmentStatusUpdate, Stats
from .seed import seed_appointments

app = FastAPI(title="ClinicCare Appointment Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    wait_for_db()
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    try:
        seed_appointments(db)
    finally:
        db.close()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "appointment-service"}


async def fetch_doctor(doctor_id: int) -> dict:
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(f"{settings.DOCTOR_SERVICE_URL}/clinic/doctors/{doctor_id}")
    if response.status_code == 404:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Doctor not found")
    response.raise_for_status()
    return response.json()


@app.get("/appointments", response_model=list[AppointmentPublic])
def list_appointments(current_user: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)) -> list[Appointment]:
    query = db.query(Appointment).order_by(Appointment.created_at.desc())

    if current_user.role == "admin":
        return query.all()

    if current_user.role == "doctor":
        doctor_name = current_user.full_name.replace("BS.", "").replace("BS", "").strip()
        return query.filter(Appointment.doctor_name.ilike(f"%{doctor_name}%")).all()

    return query.filter(Appointment.patient_user_id == current_user.id).all()


@app.post("/appointments", response_model=AppointmentPublic, status_code=status.HTTP_201_CREATED)
async def create_appointment(
    payload: AppointmentCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Appointment:
    doctor = await fetch_doctor(payload.doctor_id)
    if not doctor.get("is_active"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Doctor is inactive")

    same_slot = (
        db.query(Appointment)
        .filter(
            Appointment.doctor_id == payload.doctor_id,
            Appointment.appointment_date == payload.appointment_date,
            Appointment.appointment_time == payload.appointment_time,
            Appointment.status.in_(["pending", "confirmed"]),
        )
        .first()
    )
    if same_slot:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This doctor already has an appointment at that time")

    appointment = Appointment(
        patient_user_id=current_user.id,
        patient_name=payload.patient_name,
        patient_email=str(payload.patient_email),
        phone=payload.phone,
        doctor_id=doctor["id"],
        doctor_name=doctor["name"],
        specialty_name=doctor["specialty"]["name"],
        room=doctor["room"],
        appointment_date=payload.appointment_date,
        appointment_time=payload.appointment_time,
        symptoms=payload.symptoms,
        consultation_fee=float(doctor["consultation_fee"]),
        status="pending",
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


@app.get("/appointments/stats", response_model=Stats)
def stats(current_user: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)) -> Stats:
    require_admin(current_user)
    return Stats(
        appointments=db.query(func.count(Appointment.id)).scalar() or 0,
        pending_appointments=db.query(func.count(Appointment.id)).filter(Appointment.status == "pending").scalar() or 0,
        confirmed_appointments=db.query(func.count(Appointment.id)).filter(Appointment.status == "confirmed").scalar() or 0,
        revenue_expected=float(db.query(func.coalesce(func.sum(Appointment.consultation_fee), 0)).scalar() or 0),
    )


@app.get("/appointments/{appointment_id}", response_model=AppointmentPublic)
def get_appointment(appointment_id: int, current_user: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)) -> Appointment:
    appointment = db.get(Appointment, appointment_id)
    if not appointment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    if current_user.role != "admin" and appointment.patient_user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    return appointment


@app.patch("/appointments/{appointment_id}/status", response_model=AppointmentPublic)
def update_status(
    appointment_id: int,
    payload: AppointmentStatusUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Appointment:
    require_admin(current_user)
    appointment = db.get(Appointment, appointment_id)
    if not appointment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    appointment.status = payload.status
    appointment.admin_note = payload.admin_note
    db.commit()
    db.refresh(appointment)
    return appointment
