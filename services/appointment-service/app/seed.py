from datetime import date, timedelta
from sqlalchemy.orm import Session
from .models import Appointment


def seed_appointments(db: Session) -> None:
    if db.query(Appointment).count() > 0:
        return

    today = date.today()
    appointments = [
        Appointment(
            patient_user_id=2,
            patient_name="Vũ Đức Duy",
            patient_email="duy.patient@cliniccare.vn",
            phone="0988000002",
            doctor_id=19,
            doctor_name="BS Vũ Đức Duy",
            specialty_name="Cơ Xương Khớp",
            room="E503",
            appointment_date=today + timedelta(days=1),
            appointment_time="09:00",
            symptoms="Đau cổ tay khi tập gym, muốn kiểm tra chấn thương thể thao.",
            status="confirmed",
            consultation_fee=360000,
            admin_note="Đã xác nhận qua điện thoại.",
        ),
        Appointment(
            patient_user_id=2,
            patient_name="Vũ Đức Duy",
            patient_email="duy.patient@cliniccare.vn",
            phone="0988000002",
            doctor_id=1,
            doctor_name="BS.CKII Nguyễn Hải Nam",
            specialty_name="Tim mạch",
            room="A201",
            appointment_date=today + timedelta(days=4),
            appointment_time="14:30",
            symptoms="Muốn kiểm tra huyết áp và tư vấn sức khỏe tim mạch định kỳ.",
            status="pending",
            consultation_fee=450000,
        ),
        Appointment(
            patient_user_id=4,
            patient_name="Nguyễn Khánh Linh",
            patient_email="linh.patient@cliniccare.vn",
            phone="0911222333",
            doctor_id=6,
            doctor_name="ThS.BS Đỗ Mai Phương",
            specialty_name="Da liễu",
            room="B102",
            appointment_date=today + timedelta(days=2),
            appointment_time="10:15",
            symptoms="Mụn viêm kéo dài, cần tư vấn phác đồ điều trị.",
            status="completed",
            consultation_fee=430000,
            admin_note="Đã khám xong.",
        ),
        Appointment(
            patient_user_id=5,
            patient_name="Trần Hoàng Minh",
            patient_email="minh.patient@cliniccare.vn",
            phone="0933444555",
            doctor_id=13,
            doctor_name="BS.CKI Đặng Thái Bình",
            specialty_name="Tai Mũi Họng",
            room="D401",
            appointment_date=today + timedelta(days=3),
            appointment_time="08:30",
            symptoms="Nghẹt mũi, đau họng và ù tai nhẹ sau cảm cúm.",
            status="pending",
            consultation_fee=380000,
        ),
    ]
    db.add_all(appointments)
    db.commit()
