import { FormEvent, useEffect, useMemo, useState } from 'react'
import { api, money } from './api'
import type { Appointment, Doctor, Specialty, Stats, User } from './types'

type Tab = 'overview' | 'doctors' | 'booking' | 'appointments' | 'admin'

const defaultTimes = ['08:00', '08:30', '09:00', '10:15', '14:00', '14:30', '15:30', '16:00']

function todayPlus(days: number): string {
  const date = new Date()
  date.setDate(date.getDate() + days)
  return date.toISOString().slice(0, 10)
}

function statusLabel(status: string): string {
  const labels: Record<string, string> = {
    pending: 'Chờ xác nhận',
    confirmed: 'Đã xác nhận',
    completed: 'Đã khám',
    cancelled: 'Đã hủy',
  }
  return labels[status] || status
}

function App() {
  const [token, setToken] = useState(localStorage.getItem('cliniccare_token') || '')
  const [user, setUser] = useState<User | null>(null)
  const [loginEmail, setLoginEmail] = useState('duy.admin@cliniccare.vn')
  const [loginPassword, setLoginPassword] = useState('Duy@123456')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [tab, setTab] = useState<Tab>('overview')

  const [stats, setStats] = useState<Stats | null>(null)
  const [specialties, setSpecialties] = useState<Specialty[]>([])
  const [doctors, setDoctors] = useState<Doctor[]>([])
  const [appointments, setAppointments] = useState<Appointment[]>([])
  const [users, setUsers] = useState<User[]>([])

  const [specialtyFilter, setSpecialtyFilter] = useState('')
  const [search, setSearch] = useState('')
  const [selectedDoctorId, setSelectedDoctorId] = useState<number | ''>('')
  const [bookingDate, setBookingDate] = useState(todayPlus(1))
  const [bookingTime, setBookingTime] = useState('09:00')
  const [phone, setPhone] = useState('0988000002')
  const [symptoms, setSymptoms] = useState('Tôi muốn đặt lịch khám và tư vấn sức khỏe.')

  const selectedDoctor = useMemo(
    () => doctors.find((doctor) => doctor.id === Number(selectedDoctorId)),
    [doctors, selectedDoctorId],
  )

  async function loadPublicData() {
    const [specialtiesData, doctorsData] = await Promise.all([api.specialties(), api.doctors()])
    setSpecialties(specialtiesData)
    setDoctors(doctorsData)
    if (!selectedDoctorId && doctorsData.length) setSelectedDoctorId(doctorsData[0].id)
  }

  async function loadPrivateData(currentUser = user) {
    if (!currentUser) return
    const appointmentsData = await api.appointments()
    setAppointments(appointmentsData)
    if (currentUser.role === 'admin') {
      const [statsData, usersData] = await Promise.all([api.stats(), api.users()])
      setStats(statsData)
      setUsers(usersData)
    }
  }

  useEffect(() => {
    loadPublicData().catch((err) => setError(err.message))
  }, [])

  useEffect(() => {
    if (!token) return
    api
      .me()
      .then((me) => {
        setUser(me)
        setPhone(me.phone || phone)
        return loadPrivateData(me)
      })
      .catch(() => {
        localStorage.removeItem('cliniccare_token')
        setToken('')
      })
  }, [token])

  async function handleLogin(e: FormEvent) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const data = await api.login(loginEmail, loginPassword)
      localStorage.setItem('cliniccare_token', data.access_token)
      setToken(data.access_token)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Đăng nhập thất bại')
    } finally {
      setLoading(false)
    }
  }

  function logout() {
    localStorage.removeItem('cliniccare_token')
    setToken('')
    setUser(null)
    setStats(null)
    setAppointments([])
    setUsers([])
    setTab('overview')
  }

  async function applyDoctorFilter() {
    const params = new URLSearchParams()
    if (specialtyFilter) params.set('specialty_id', specialtyFilter)
    if (search.trim()) params.set('q', search.trim())
    const query = params.toString() ? `?${params.toString()}` : ''
    const data = await api.doctors(query)
    setDoctors(data)
  }

  async function handleBooking(e: FormEvent) {
    e.preventDefault()
    if (!user || !selectedDoctor) return
    setError('')
    setLoading(true)
    try {
      await api.createAppointment({
        doctor_id: selectedDoctor.id,
        appointment_date: bookingDate,
        appointment_time: bookingTime,
        patient_name: user.full_name,
        patient_email: user.email,
        phone,
        symptoms,
      })
      await loadPrivateData(user)
      setTab('appointments')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Đặt lịch thất bại')
    } finally {
      setLoading(false)
    }
  }

  async function changeStatus(appointment: Appointment, status: string) {
    await api.updateAppointmentStatus(appointment.id, {
      status,
      admin_note: status === 'confirmed' ? 'Đã xác nhận bởi quầy lễ tân.' : appointment.admin_note,
    })
    if (user) await loadPrivateData(user)
  }

  if (!user) {
    return (
      <main className="auth-page">
        <section className="hero-panel">
          <div className="badge">ClinicCare Microservices</div>
          <h1>Hệ thống đặt lịch khám phòng khám</h1>
          <p>
            Domain nghiệp vụ: quản lý chuyên khoa, bác sĩ, đặt lịch khám, xác thực JWT và dashboard quản trị.
          </p>
          <div className="architecture-line">
            <span>React</span>
            <span>API Gateway</span>
            <span>Auth</span>
            <span>Doctor</span>
            <span>Appointment</span>
            <span>PostgreSQL</span>
          </div>
        </section>
        <section className="login-card">
          <h2>Đăng nhập demo</h2>
          <form onSubmit={handleLogin}>
            <label>Email</label>
            <input value={loginEmail} onChange={(e) => setLoginEmail(e.target.value)} />
            <label>Mật khẩu</label>
            <input type="password" value={loginPassword} onChange={(e) => setLoginPassword(e.target.value)} />
            {error && <div className="error">{error}</div>}
            <button disabled={loading}>{loading ? 'Đang đăng nhập...' : 'Đăng nhập'}</button>
          </form>
          <div className="demo-box">
            <strong>Tài khoản Vũ Đức Duy</strong>
            <p>Admin: duy.admin@cliniccare.vn / Duy@123456</p>
            <p>Bệnh nhân: duy.patient@cliniccare.vn / Duy@123456</p>
            <p>Bác sĩ: duy.doctor@cliniccare.vn / Duy@123456</p>
          </div>
        </section>
      </main>
    )
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <div className="badge">ClinicCare</div>
          <h1>Đặt lịch khám phòng khám</h1>
          <p>Xin chào, {user.full_name} · {user.role}</p>
        </div>
        <button className="ghost" onClick={logout}>Đăng xuất</button>
      </header>

      <nav className="tabs">
        <button className={tab === 'overview' ? 'active' : ''} onClick={() => setTab('overview')}>Tổng quan</button>
        <button className={tab === 'doctors' ? 'active' : ''} onClick={() => setTab('doctors')}>Bác sĩ</button>
        <button className={tab === 'booking' ? 'active' : ''} onClick={() => setTab('booking')}>Đặt lịch</button>
        <button className={tab === 'appointments' ? 'active' : ''} onClick={() => setTab('appointments')}>Lịch hẹn của tôi</button>
        {user.role === 'admin' && <button className={tab === 'admin' ? 'active' : ''} onClick={() => setTab('admin')}>Admin</button>}
      </nav>

      {error && <div className="error wide">{error}</div>}

      {tab === 'overview' && (
        <section>
          <div className="grid stats-grid">
            <div className="stat-card"><span>Chuyên khoa</span><strong>{specialties.length}</strong></div>
            <div className="stat-card"><span>Bác sĩ đang khám</span><strong>{doctors.length}</strong></div>
            <div className="stat-card"><span>Lịch hẹn của bạn</span><strong>{appointments.length}</strong></div>
            <div className="stat-card"><span>Vai trò</span><strong>{user.role}</strong></div>
          </div>
          {user.role === 'admin' && stats && (
            <div className="grid stats-grid admin-stats">
              <div className="stat-card"><span>Tổng user</span><strong>{stats.users}</strong></div>
              <div className="stat-card"><span>Tổng lịch hẹn</span><strong>{stats.appointments}</strong></div>
              <div className="stat-card"><span>Chờ xác nhận</span><strong>{stats.pending_appointments}</strong></div>
              <div className="stat-card"><span>Doanh thu dự kiến</span><strong>{money(stats.revenue_expected)}</strong></div>
            </div>
          )}
          <section className="content-card">
            <h2>Kịch bản demo nhanh</h2>
            <ol>
              <li>Lọc bác sĩ theo chuyên khoa ở tab Bác sĩ.</li>
              <li>Chọn bác sĩ và tạo lịch khám mới ở tab Đặt lịch.</li>
              <li>Xem lịch vừa tạo ở tab Lịch hẹn của tôi.</li>
              <li>Admin vào tab Admin để xác nhận lịch hẹn và xem user toàn hệ thống.</li>
            </ol>
          </section>
        </section>
      )}

      {tab === 'doctors' && (
        <section>
          <div className="filter-bar">
            <select value={specialtyFilter} onChange={(e) => setSpecialtyFilter(e.target.value)}>
              <option value="">Tất cả chuyên khoa</option>
              {specialties.map((specialty) => <option key={specialty.id} value={specialty.id}>{specialty.icon} {specialty.name}</option>)}
            </select>
            <input placeholder="Tìm bác sĩ hoặc chuyên khoa..." value={search} onChange={(e) => setSearch(e.target.value)} />
            <button onClick={applyDoctorFilter}>Lọc</button>
          </div>
          <div className="doctor-grid">
            {doctors.map((doctor) => (
              <article className="doctor-card" key={doctor.id}>
                <img src={doctor.avatar_url} alt={doctor.name} />
                <div>
                  <span className="pill">{doctor.specialty.icon} {doctor.specialty.name}</span>
                  <h3>{doctor.name}</h3>
                  <p className="muted">{doctor.title} · {doctor.years_experience} năm kinh nghiệm</p>
                  <p>{doctor.bio}</p>
                  <div className="doctor-meta">
                    <span>⭐ {doctor.rating}</span>
                    <span>Phòng {doctor.room}</span>
                    <span>{money(doctor.consultation_fee)}</span>
                  </div>
                  <p className="muted">Lịch khám: {doctor.available_days}</p>
                  <button onClick={() => { setSelectedDoctorId(doctor.id); setTab('booking') }}>Đặt lịch với bác sĩ này</button>
                </div>
              </article>
            ))}
          </div>
        </section>
      )}

      {tab === 'booking' && (
        <section className="content-card booking-layout">
          <div>
            <h2>Đặt lịch khám</h2>
            <form className="booking-form" onSubmit={handleBooking}>
              <label>Bác sĩ</label>
              <select value={selectedDoctorId} onChange={(e) => setSelectedDoctorId(Number(e.target.value))}>
                {doctors.map((doctor) => <option key={doctor.id} value={doctor.id}>{doctor.name} - {doctor.specialty.name}</option>)}
              </select>
              <label>Ngày khám</label>
              <input type="date" min={todayPlus(0)} value={bookingDate} onChange={(e) => setBookingDate(e.target.value)} />
              <label>Giờ khám</label>
              <select value={bookingTime} onChange={(e) => setBookingTime(e.target.value)}>
                {defaultTimes.map((time) => <option key={time} value={time}>{time}</option>)}
              </select>
              <label>Số điện thoại</label>
              <input value={phone} onChange={(e) => setPhone(e.target.value)} />
              <label>Triệu chứng/lý do khám</label>
              <textarea value={symptoms} onChange={(e) => setSymptoms(e.target.value)} />
              <button disabled={loading}>{loading ? 'Đang tạo lịch...' : 'Xác nhận đặt lịch'}</button>
            </form>
          </div>
          {selectedDoctor && (
            <aside className="selected-doctor">
              <img src={selectedDoctor.avatar_url} alt={selectedDoctor.name} />
              <h3>{selectedDoctor.name}</h3>
              <p>{selectedDoctor.title}</p>
              <p><strong>Chuyên khoa:</strong> {selectedDoctor.specialty.name}</p>
              <p><strong>Phòng:</strong> {selectedDoctor.room}</p>
              <p><strong>Phí khám:</strong> {money(selectedDoctor.consultation_fee)}</p>
              <p><strong>Lịch làm việc:</strong> {selectedDoctor.available_days}</p>
            </aside>
          )}
        </section>
      )}

      {tab === 'appointments' && (
        <section className="content-card">
          <h2>{user.role === 'admin' ? 'Lịch hẹn toàn hệ thống' : 'Lịch hẹn của tôi'}</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Mã</th><th>Bệnh nhân</th><th>Bác sĩ</th><th>Chuyên khoa</th><th>Thời gian</th><th>Trạng thái</th><th>Phí</th>
                </tr>
              </thead>
              <tbody>
                {appointments.map((item) => (
                  <tr key={item.id}>
                    <td>#{item.id}</td>
                    <td>{item.patient_name}<br /><span>{item.phone}</span></td>
                    <td>{item.doctor_name}<br /><span>Phòng {item.room}</span></td>
                    <td>{item.specialty_name}</td>
                    <td>{item.appointment_date} {item.appointment_time}</td>
                    <td><span className={`status ${item.status}`}>{statusLabel(item.status)}</span></td>
                    <td>{money(item.consultation_fee)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {tab === 'admin' && user.role === 'admin' && (
        <section className="admin-layout">
          <div className="content-card">
            <h2>Người dùng</h2>
            <div className="table-wrap small-table">
              <table>
                <thead><tr><th>Email</th><th>Họ tên</th><th>Vai trò</th><th>SĐT</th></tr></thead>
                <tbody>
                  {users.map((u) => <tr key={u.id}><td>{u.email}</td><td>{u.full_name}</td><td>{u.role}</td><td>{u.phone}</td></tr>)}
                </tbody>
              </table>
            </div>
          </div>
          <div className="content-card">
            <h2>Xác nhận lịch hẹn</h2>
            {appointments.slice(0, 8).map((appointment) => (
              <div className="admin-appointment" key={appointment.id}>
                <div>
                  <strong>#{appointment.id} · {appointment.patient_name}</strong>
                  <p>{appointment.doctor_name} · {appointment.appointment_date} {appointment.appointment_time}</p>
                  <span className={`status ${appointment.status}`}>{statusLabel(appointment.status)}</span>
                </div>
                <div className="action-row">
                  <button onClick={() => changeStatus(appointment, 'confirmed')}>Xác nhận</button>
                  <button className="ghost" onClick={() => changeStatus(appointment, 'completed')}>Đã khám</button>
                  <button className="danger" onClick={() => changeStatus(appointment, 'cancelled')}>Hủy</button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </main>
  )
}

export default App
