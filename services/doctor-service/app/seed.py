from sqlalchemy.orm import Session
from .models import Doctor, Specialty

IMG = "https://images.unsplash.com/{photo}?auto=format&fit=crop&w=900&q=80"


def seed_doctors(db: Session) -> None:
    if db.query(Specialty).count() > 0:
        return

    specialties = [
        Specialty(name="Tim mạch", icon="❤️", description="Khám tăng huyết áp, đau ngực, rối loạn nhịp tim và tư vấn sức khỏe tim mạch."),
        Specialty(name="Da liễu", icon="🧴", description="Khám mụn, viêm da, nấm da, dị ứng, tư vấn chăm sóc da và điều trị thẩm mỹ cơ bản."),
        Specialty(name="Nhi khoa", icon="🧸", description="Khám trẻ em, sốt, ho, dinh dưỡng, tiêm chủng và theo dõi phát triển."),
        Specialty(name="Tai Mũi Họng", icon="👂", description="Khám viêm xoang, viêm họng, ù tai, dị ứng mũi và bệnh đường hô hấp trên."),
        Specialty(name="Cơ Xương Khớp", icon="🦴", description="Khám đau vai gáy, thoái hóa khớp, chấn thương thể thao và phục hồi vận động."),
        Specialty(name="Sức khỏe tổng quát", icon="🩺", description="Khám tổng quát, tư vấn xét nghiệm, tầm soát bệnh lý và theo dõi sức khỏe định kỳ."),
    ]
    db.add_all(specialties)
    db.flush()

    data = [
        (1, "BS.CKII Nguyễn Hải Nam", "Trưởng khoa Tim mạch", "photo-1537368910025-700350fe46c7", "A201", 18, 450000, 4.9, "Thứ 2, Thứ 4, Thứ 6", "Chuyên sâu tăng huyết áp, đau thắt ngực và tư vấn dự phòng bệnh tim mạch."),
        (1, "ThS.BS Lê Thu Hà", "Bác sĩ Tim mạch can thiệp", "photo-1559839734-2b71ea197ec2", "A202", 12, 420000, 4.8, "Thứ 3, Thứ 5, Thứ 7", "Theo dõi rối loạn nhịp tim, siêu âm tim và quản lý nguy cơ tim mạch."),
        (1, "BS Phạm Quốc Việt", "Bác sĩ Nội tim mạch", "photo-1622253692010-333f2da6031d", "A203", 9, 350000, 4.7, "Thứ 2, Thứ 5", "Tư vấn thay đổi lối sống, kiểm soát cholesterol và huyết áp."),
        (1, "BS Vũ Minh Châu", "Bác sĩ Tim mạch", "photo-1651008376811-b90baee60c1f", "A204", 7, 330000, 4.6, "Thứ 4, Chủ nhật", "Khám ban đầu đau ngực, hồi hộp, khó thở và đọc điện tâm đồ."),
        (2, "BS.CKI Trần Ngọc Anh", "Bác sĩ Da liễu", "photo-1582750433449-648ed127bb54", "B101", 14, 390000, 4.9, "Thứ 2, Thứ 3, Thứ 6", "Điều trị mụn, viêm da cơ địa, nấm da và dị ứng da thường gặp."),
        (2, "ThS.BS Đỗ Mai Phương", "Bác sĩ Da liễu thẩm mỹ", "photo-1594824476967-48c8b964273f", "B102", 11, 430000, 4.8, "Thứ 3, Thứ 5, Thứ 7", "Tư vấn chăm sóc da, laser cơ bản và điều trị sẹo mụn."),
        (2, "BS Hoàng Đức Mạnh", "Bác sĩ Da liễu", "photo-1612349317150-e413f6a5b16d", "B103", 8, 320000, 4.7, "Thứ 4, Thứ 6", "Khám tổn thương da, viêm da tiếp xúc và bệnh da nghề nghiệp."),
        (2, "BS Nguyễn Lan Hương", "Bác sĩ Da liễu trẻ em", "photo-1607990281513-2c110a25bd8c", "B104", 6, 300000, 4.6, "Thứ 5, Chủ nhật", "Theo dõi dị ứng, rôm sảy, chàm sữa và bệnh da ở trẻ nhỏ."),
        (3, "BS.CKII Phạm Hồng Sơn", "Trưởng khoa Nhi", "photo-1576091160550-2173dba999ef", "C301", 20, 460000, 4.9, "Thứ 2, Thứ 4, Thứ 7", "Khám bệnh nhi, tư vấn dinh dưỡng, phát triển thể chất và miễn dịch."),
        (3, "ThS.BS Lê Ngọc Diệp", "Bác sĩ Nhi hô hấp", "photo-1551601651-2a8555f1a136", "C302", 13, 400000, 4.8, "Thứ 3, Thứ 5", "Điều trị ho kéo dài, viêm phế quản, hen trẻ em và viêm phổi."),
        (3, "BS Trần Bảo Long", "Bác sĩ Nhi tổng quát", "photo-1580281657527-47f249e8f4df", "C303", 8, 330000, 4.7, "Thứ 2, Thứ 6", "Khám sốt, rối loạn tiêu hóa, tư vấn chăm sóc trẻ tại nhà."),
        (3, "BS Nguyễn Minh Khuê", "Bác sĩ Dinh dưỡng nhi", "photo-1637059824899-a441006a6875", "C304", 7, 340000, 4.6, "Thứ 4, Chủ nhật", "Theo dõi biếng ăn, thấp còi, thừa cân và xây dựng thực đơn cho trẻ."),
        (4, "BS.CKI Đặng Thái Bình", "Bác sĩ Tai Mũi Họng", "photo-1622902046580-2b47f47f5471", "D401", 15, 380000, 4.8, "Thứ 2, Thứ 5, Thứ 7", "Khám viêm xoang, viêm họng, viêm tai giữa và rối loạn thính lực."),
        (4, "ThS.BS Hà Thanh Mai", "Bác sĩ Dị ứng hô hấp", "photo-1527613426441-4da17471b66d", "D402", 10, 360000, 4.7, "Thứ 3, Thứ 6", "Điều trị viêm mũi dị ứng, nghẹt mũi kéo dài và hắt hơi theo mùa."),
        (4, "BS Lưu Đức Anh", "Bác sĩ Nội soi TMH", "photo-1581056771107-24ca5f033842", "D403", 9, 350000, 4.7, "Thứ 4, Thứ 7", "Nội soi tai mũi họng, đánh giá polyp mũi và viêm amidan."),
        (4, "BS Phạm Quỳnh Trang", "Bác sĩ Tai Mũi Họng trẻ em", "photo-1623854767648-e7bb8009f0db", "D404", 6, 310000, 4.6, "Thứ 5, Chủ nhật", "Khám viêm tai, VA, amidan và các bệnh hô hấp trên ở trẻ."),
        (5, "BS.CKII Nguyễn Xuân Trường", "Trưởng khoa Cơ Xương Khớp", "photo-1532938911079-1b06ac7ceec7", "E501", 19, 470000, 4.9, "Thứ 2, Thứ 4, Thứ 6", "Điều trị thoái hóa khớp, đau lưng, đau vai gáy và bệnh lý cột sống."),
        (5, "ThS.BS Bùi Thị Ngân", "Bác sĩ Phục hồi chức năng", "photo-1550831107-1553da8c8464", "E502", 12, 410000, 4.8, "Thứ 3, Thứ 5", "Tư vấn bài tập phục hồi sau chấn thương, đau cổ vai gáy và khớp gối."),
        (5, "BS Vũ Đức Duy", "Bác sĩ Chấn thương thể thao", "photo-1560250097-0b93528c311a", "E503", 9, 360000, 4.8, "Thứ 2, Thứ 7", "Khám bong gân, đau khớp khi vận động, chấn thương thể thao và vật lý trị liệu."),
        (5, "BS Đào Minh Nhật", "Bác sĩ Cơ Xương Khớp", "photo-1605684954998-685c79d6a018", "E504", 7, 320000, 4.6, "Thứ 4, Chủ nhật", "Khám đau gót chân, tê bì tay chân và tư vấn ergonomics văn phòng."),
        (6, "BS.CKII Lê Quang Huy", "Bác sĩ Nội tổng quát", "photo-1624727828489-a1e03b79bba8", "F601", 21, 480000, 4.9, "Thứ 2, Thứ 3, Thứ 6", "Khám tổng quát, đọc kết quả xét nghiệm và tư vấn tầm soát bệnh mạn tính."),
        (6, "ThS.BS Nguyễn Phương Thảo", "Bác sĩ Y học gia đình", "photo-1607746882042-944635dfe10e", "F602", 14, 390000, 4.8, "Thứ 3, Thứ 5, Thứ 7", "Quản lý sức khỏe gia đình, theo dõi bệnh nền và tư vấn phòng bệnh."),
        (6, "BS Trịnh Anh Dũng", "Bác sĩ Khám sức khỏe doanh nghiệp", "photo-1556157382-97eda2d62296", "F603", 10, 350000, 4.7, "Thứ 4, Thứ 6", "Thiết kế gói khám sức khỏe định kỳ và phân tầng nguy cơ sau khám."),
        (6, "BS Hoàng Bảo Ngọc", "Bác sĩ Tư vấn lối sống", "photo-1619946794135-5bc917a27793", "F604", 6, 310000, 4.6, "Thứ 5, Chủ nhật", "Tư vấn giấc ngủ, dinh dưỡng, vận động và quản lý stress."),
    ]

    doctors = [
        Doctor(
            specialty_id=specialty_id,
            name=name,
            title=title,
            avatar_url=IMG.format(photo=photo),
            room=room,
            years_experience=years,
            consultation_fee=fee,
            rating=rating,
            available_days=days,
            bio=bio,
        )
        for specialty_id, name, title, photo, room, years, fee, rating, days, bio in data
    ]
    db.add_all(doctors)
    db.commit()
