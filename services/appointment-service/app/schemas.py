from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AppointmentCreate(BaseModel):
    doctor_id: int
    appointment_date: date
    appointment_time: str = Field(min_length=4, max_length=20)
    patient_name: str = Field(min_length=2, max_length=255)
    patient_email: EmailStr
    phone: str = Field(min_length=8, max_length=30)
    symptoms: str = Field(min_length=5, max_length=1000)


class AppointmentStatusUpdate(BaseModel):
    status: str = Field(pattern="^(pending|confirmed|completed|cancelled)$")
    admin_note: str = Field(default="", max_length=1000)


class AppointmentPublic(BaseModel):
    id: int
    patient_user_id: int
    patient_name: str
    patient_email: str
    phone: str
    doctor_id: int
    doctor_name: str
    specialty_name: str
    room: str
    appointment_date: date
    appointment_time: str
    symptoms: str
    status: str
    consultation_fee: float
    admin_note: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class Stats(BaseModel):
    appointments: int
    pending_appointments: int
    confirmed_appointments: int
    revenue_expected: float
