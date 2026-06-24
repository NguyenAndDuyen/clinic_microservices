from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class SpecialtyPublic(BaseModel):
    id: int
    name: str
    description: str
    icon: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class DoctorCreate(BaseModel):
    specialty_id: int
    name: str = Field(min_length=2, max_length=255)
    title: str = Field(min_length=2, max_length=255)
    avatar_url: str = Field(min_length=5, max_length=1000)
    room: str = Field(min_length=1, max_length=50)
    bio: str = Field(min_length=10)
    years_experience: int = Field(ge=0, le=60)
    consultation_fee: float = Field(ge=0)
    rating: float = Field(default=4.8, ge=0, le=5)
    available_days: str = Field(min_length=2, max_length=255)
    is_active: bool = True


class DoctorUpdate(BaseModel):
    specialty_id: int | None = None
    name: str | None = Field(default=None, min_length=2, max_length=255)
    title: str | None = Field(default=None, min_length=2, max_length=255)
    avatar_url: str | None = Field(default=None, min_length=5, max_length=1000)
    room: str | None = Field(default=None, min_length=1, max_length=50)
    bio: str | None = Field(default=None, min_length=10)
    years_experience: int | None = Field(default=None, ge=0, le=60)
    consultation_fee: float | None = Field(default=None, ge=0)
    rating: float | None = Field(default=None, ge=0, le=5)
    available_days: str | None = Field(default=None, min_length=2, max_length=255)
    is_active: bool | None = None


class DoctorPublic(BaseModel):
    id: int
    specialty_id: int
    name: str
    title: str
    avatar_url: str
    room: str
    bio: str
    years_experience: int
    consultation_fee: float
    rating: float
    available_days: str
    is_active: bool
    created_at: datetime
    specialty: SpecialtyPublic
    model_config = ConfigDict(from_attributes=True)


class Stats(BaseModel):
    specialties: int
    doctors: int
    active_doctors: int
