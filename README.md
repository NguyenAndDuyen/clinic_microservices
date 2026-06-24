# ClinicCare Microservices - Hệ thống đặt lịch khám phòng khám

Đây là project full-stack microservices hoàn chỉnh để báo cáo môn kiến trúc hướng dịch vụ/microservices. Domain nghiệp vụ là **đặt lịch khám phòng khám đa khoa**.

## 1. Thành phần hệ thống

| Service | Port local | Công nghệ | Trách nhiệm |
|---|---:|---|---|
| `api-gateway` | 8000 | FastAPI + HTTPX | Điểm vào duy nhất cho frontend, xác thực token và chuyển request tới service nội bộ |
| `auth-service` | 8001 | FastAPI + PostgreSQL + JWT | Đăng nhập, đăng ký, phân quyền admin/patient, quản lý tài khoản |
| `doctor-service` | 8002 | FastAPI + PostgreSQL | Quản lý chuyên khoa, bác sĩ, hồ sơ bác sĩ, phí khám, lịch làm việc |
| `appointment-service` | 8003 | FastAPI + PostgreSQL | Đặt lịch khám, xem lịch sử, thống kê lịch hẹn/doanh thu |
| `frontend` | 5173 | React + TypeScript + Vite | Giao diện đăng nhập, danh sách bác sĩ, đặt lịch, lịch hẹn, admin dashboard |
| `postgres` | 5432 | PostgreSQL 16 | Lưu 3 database riêng: `auth_db`, `doctor_db`, `appointment_db` |

## 2. Cách chạy nhanh

Yêu cầu máy đã cài Docker Desktop.

```bash
docker compose up --build
```

Sau khi chạy xong, mở:

- Frontend: http://localhost:5173
- API Gateway docs: http://localhost:8000/docs
- Auth Service docs: http://localhost:8001/docs
- Doctor Service docs: http://localhost:8002/docs
- Appointment Service docs: http://localhost:8003/docs

Nếu muốn reset dữ liệu mẫu:

```bash
docker compose down -v
docker compose up --build
```

## 3. Tài khoản demo theo tên Vũ Đức Duy

| Vai trò | Email | Mật khẩu | Tên hiển thị |
|---|---|---|---|
| Admin | `duy.admin@cliniccare.vn` | `Duy@123456` | Vũ Đức Duy |
| Bệnh nhân | `duy.patient@cliniccare.vn` | `Duy@123456` | Vũ Đức Duy |
| Bác sĩ demo | `duy.doctor@cliniccare.vn` | `Duy@123456` | BS. Vũ Đức Duy |

> Khi báo cáo, bạn nên đăng nhập Admin trước để xem thống kê toàn hệ thống, sau đó đăng nhập Bệnh nhân để demo đặt lịch.

## 4. Dữ liệu mẫu đã có sẵn

- 6 chuyên khoa: Tim mạch, Da liễu, Nhi khoa, Tai Mũi Họng, Cơ Xương Khớp, Sức khỏe tổng quát.
- 24 bác sĩ mẫu, mỗi bác sĩ có ảnh đại diện bằng URL ảnh thật từ Unsplash/CDN.
- 4 lịch hẹn mẫu gắn với tài khoản Vũ Đức Duy và các bệnh nhân khác.
- Thống kê admin: số user, số bác sĩ, số chuyên khoa, số lịch hẹn, doanh thu dự kiến.

Lưu ý: Ảnh được dùng dạng URL online để project nhẹ và ảnh trông tự nhiên hơn. Khi demo giao diện có ảnh, máy cần có internet.

## 5. Flow demo gợi ý với thầy

1. Mở http://localhost:5173.
2. Đăng nhập Admin:
   - Email: `duy.admin@cliniccare.vn`
   - Password: `Duy@123456`
3. Vào tab **Tổng quan** để xem thống kê từ nhiều service.
4. Vào tab **Bác sĩ** để lọc theo chuyên khoa, xem 24 bác sĩ mẫu.
5. Vào tab **Admin** để xem danh sách người dùng và lịch hẹn toàn hệ thống.
6. Đăng xuất, đăng nhập tài khoản bệnh nhân `duy.patient@cliniccare.vn`.
7. Chọn một bác sĩ, đặt lịch khám mới.
8. Vào tab **Lịch hẹn của tôi** để kiểm tra lịch vừa tạo.
9. Mở http://localhost:8000/docs để chứng minh API Gateway có tài liệu OpenAPI.

## 6. Các API chính

### Auth qua Gateway

- `POST /api/auth/login`
- `POST /api/auth/register`
- `GET /api/auth/me`
- `GET /api/admin/users`

### Bác sĩ/chuyên khoa

- `GET /api/clinic/specialties`
- `GET /api/clinic/doctors`
- `GET /api/clinic/doctors/{doctor_id}`
- `POST /api/clinic/doctors` - Admin
- `PUT /api/clinic/doctors/{doctor_id}` - Admin
- `DELETE /api/clinic/doctors/{doctor_id}` - Admin

### Lịch hẹn

- `GET /api/appointments`
- `POST /api/appointments`
- `GET /api/appointments/{appointment_id}`
- `PATCH /api/appointments/{appointment_id}/status` - Admin
- `GET /api/admin/stats` - Admin

## 7. Kiến trúc tóm tắt

```text
Browser React/Vite
      |
      v
API Gateway FastAPI :8000
      |-- Auth Service :8001 -> auth_db
      |-- Doctor Service :8002 -> doctor_db
      |-- Appointment Service :8003 -> appointment_db
                              |
                              +-- gọi Doctor Service để lấy thông tin bác sĩ khi đặt lịch
```

Điểm nên nhấn mạnh khi thuyết trình:

- Frontend không gọi trực tiếp từng service, mà gọi qua API Gateway.
- Token JWT được cấp bởi Auth Service và được Gateway xác minh trước khi chuyển request.
- Doctor Service sở hữu dữ liệu bác sĩ/chuyên khoa.
- Appointment Service sở hữu dữ liệu lịch hẹn, không lưu toàn bộ bảng bác sĩ mà chỉ lưu snapshot tên bác sĩ/chuyên khoa/phí khám tại thời điểm đặt lịch.
- Mỗi service có database riêng, đúng tinh thần microservices hơn template monolith.

## 8. Cấu trúc thư mục

```text
cliniccare-microservices/
├── docker-compose.yml
├── frontend/
├── infra/postgres/init-multiple-dbs.sh
├── services/
│   ├── api-gateway/
│   ├── auth-service/
│   ├── doctor-service/
│   └── appointment-service/
└── docs/ARCHITECTURE.md
```

## 9. Lỗi hay gặp

### Port bị trùng

Nếu máy đang dùng port 5173 hoặc 8000, hãy tắt tiến trình đó hoặc đổi port trong `docker-compose.yml`.

### Đổi code nhưng dữ liệu cũ vẫn còn

Do PostgreSQL dùng volume. Chạy:

```bash
docker compose down -v
docker compose up --build
```

### Ảnh không hiện

Ảnh là URL online. Hãy kiểm tra internet hoặc thay URL ảnh trong file:

```text
services/doctor-service/app/seed.py
```
