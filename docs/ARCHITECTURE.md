# Phân tích kiến trúc ClinicCare Microservices

## 1. Bối cảnh nghiệp vụ

ClinicCare là hệ thống đặt lịch khám cho phòng khám đa khoa. Người dùng có thể xem danh sách bác sĩ, lọc theo chuyên khoa và đặt lịch khám. Quản trị viên có thể xem toàn bộ tài khoản, lịch hẹn và thống kê vận hành.

## 2. Bounded Context

| Bounded Context | Service triển khai | Dữ liệu sở hữu |
|---|---|---|
| Identity & Access | `auth-service` | User, role, password hash |
| Doctor Catalog | `doctor-service` | Specialty, Doctor |
| Appointment Booking | `appointment-service` | Appointment |
| Edge/API Composition | `api-gateway` | Không sở hữu DB, chỉ điều phối request |

## 3. Luồng đặt lịch khám

1. Bệnh nhân đăng nhập, nhận JWT từ Auth Service.
2. Frontend gửi JWT tới API Gateway.
3. Gateway gọi Auth Service `/auth/verify` để xác thực token.
4. Frontend lấy danh sách bác sĩ từ Doctor Service qua Gateway.
5. Khi đặt lịch, Appointment Service gọi Doctor Service để lấy snapshot bác sĩ.
6. Appointment Service lưu lịch hẹn kèm tên bác sĩ, chuyên khoa, phí khám, thông tin bệnh nhân.

## 4. Điểm thiết kế quan trọng

- Không để frontend truy cập database trực tiếp.
- Không để người dùng tự truyền `patient_user_id`; Gateway lấy từ JWT và truyền qua header nội bộ.
- Lịch hẹn lưu snapshot thông tin bác sĩ để tránh thay đổi phí/tên bác sĩ làm sai lịch hẹn cũ.
- Admin mới được xem toàn bộ user và toàn bộ lịch hẹn.
- Mỗi service có database riêng để thể hiện đúng tư duy microservices.

## 5. Có thể mở rộng

- Thêm Notification Service gửi email/SMS nhắc lịch.
- Thêm Payment Service thanh toán phí khám.
- Thêm Medical Record Service quản lý hồ sơ bệnh án.
- Thêm API Gateway rate limiting, refresh token, audit log.
- Thêm message broker để phát event `AppointmentCreated`.
