from sqlalchemy.orm import Session
from .models import User
from .security import hash_password


def seed_users(db: Session) -> None:
    if db.query(User).count() > 0:
        return

    users = [
        User(
            email="duy.admin@cliniccare.vn",
            full_name="Vũ Đức Duy",
            phone="0988000001",
            role="admin",
            hashed_password=hash_password("Duy@123456"),
        ),
        User(
            email="duy.patient@cliniccare.vn",
            full_name="Vũ Đức Duy",
            phone="0988000002",
            role="patient",
            hashed_password=hash_password("Duy@123456"),
        ),
        User(
            email="duy.doctor@cliniccare.vn",
            full_name="BS. Vũ Đức Duy",
            phone="0988000003",
            role="doctor",
            hashed_password=hash_password("Duy@123456"),
        ),
        User(
            email="linh.patient@cliniccare.vn",
            full_name="Nguyễn Khánh Linh",
            phone="0911222333",
            role="patient",
            hashed_password=hash_password("Patient@123"),
        ),
        User(
            email="minh.patient@cliniccare.vn",
            full_name="Trần Hoàng Minh",
            phone="0933444555",
            role="patient",
            hashed_password=hash_password("Patient@123"),
        ),
    ]
    db.add_all(users)
    db.commit()
