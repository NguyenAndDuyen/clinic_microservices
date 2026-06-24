from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload
from .db import Base, engine, get_db, wait_for_db
from .deps import CurrentUser, get_current_user, require_admin
from .models import Doctor, Specialty
from .schemas import DoctorCreate, DoctorPublic, DoctorUpdate, SpecialtyPublic, Stats
from .seed import seed_doctors

app = FastAPI(title="ClinicCare Doctor Service", version="1.0.0")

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
        seed_doctors(db)
    finally:
        db.close()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "doctor-service"}


@app.get("/clinic/specialties", response_model=list[SpecialtyPublic])
def list_specialties(db: Session = Depends(get_db)) -> list[Specialty]:
    return db.query(Specialty).order_by(Specialty.id).all()


@app.get("/clinic/doctors", response_model=list[DoctorPublic])
def list_doctors(
    specialty_id: int | None = None,
    q: str | None = None,
    active_only: bool = True,
    db: Session = Depends(get_db),
) -> list[Doctor]:
    query = db.query(Doctor).options(joinedload(Doctor.specialty)).join(Specialty)
    if active_only:
        query = query.filter(Doctor.is_active.is_(True))
    if specialty_id:
        query = query.filter(Doctor.specialty_id == specialty_id)
    if q:
        keyword = f"%{q.lower()}%"
        query = query.filter(or_(func.lower(Doctor.name).like(keyword), func.lower(Specialty.name).like(keyword)))
    return query.order_by(Doctor.rating.desc(), Doctor.name).all()


@app.get("/clinic/doctors/{doctor_id}", response_model=DoctorPublic)
def doctor_detail(doctor_id: int, db: Session = Depends(get_db)) -> Doctor:
    doctor = db.query(Doctor).options(joinedload(Doctor.specialty)).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor not found")
    return doctor


@app.post("/clinic/doctors", response_model=DoctorPublic, status_code=status.HTTP_201_CREATED)
def create_doctor(payload: DoctorCreate, current_user: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)) -> Doctor:
    require_admin(current_user)
    specialty = db.get(Specialty, payload.specialty_id)
    if not specialty:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Specialty not found")
    doctor = Doctor(**payload.model_dump())
    db.add(doctor)
    db.commit()
    return db.query(Doctor).options(joinedload(Doctor.specialty)).filter(Doctor.id == doctor.id).first()


@app.put("/clinic/doctors/{doctor_id}", response_model=DoctorPublic)
def update_doctor(
    doctor_id: int,
    payload: DoctorUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Doctor:
    require_admin(current_user)
    doctor = db.query(Doctor).options(joinedload(Doctor.specialty)).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor not found")
    data = payload.model_dump(exclude_unset=True)
    if "specialty_id" in data and not db.get(Specialty, data["specialty_id"]):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Specialty not found")
    for key, value in data.items():
        setattr(doctor, key, value)
    db.commit()
    db.refresh(doctor)
    return doctor


@app.delete("/clinic/doctors/{doctor_id}")
def delete_doctor(doctor_id: int, current_user: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)) -> dict[str, str]:
    require_admin(current_user)
    doctor = db.get(Doctor, doctor_id)
    if not doctor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor not found")
    doctor.is_active = False
    db.commit()
    return {"message": "Doctor deactivated"}


@app.get("/clinic/stats", response_model=Stats)
def stats(db: Session = Depends(get_db)) -> Stats:
    return Stats(
        specialties=db.query(func.count(Specialty.id)).scalar() or 0,
        doctors=db.query(func.count(Doctor.id)).scalar() or 0,
        active_doctors=db.query(func.count(Doctor.id)).filter(Doctor.is_active.is_(True)).scalar() or 0,
    )
