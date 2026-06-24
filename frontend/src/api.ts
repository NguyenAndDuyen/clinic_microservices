import type { Appointment, Doctor, Specialty, Stats, User } from './types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem('cliniccare_token')
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  }
  if (token) headers.Authorization = `Bearer ${token}`

  const res = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })
  if (!res.ok) {
    let message = `HTTP ${res.status}`
    try {
      const data = await res.json()
      message = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail)
    } catch {
      message = await res.text()
    }
    throw new Error(message)
  }
  if (res.status === 204) return undefined as T
  return res.json() as Promise<T>
}

export const api = {
  login: (email: string, password: string) =>
    request<{ access_token: string; token_type: string }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
  register: (payload: { email: string; password: string; full_name: string; phone: string }) =>
    request<User>('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  me: () => request<User>('/api/auth/me'),
  users: () => request<User[]>('/api/admin/users'),
  stats: () => request<Stats>('/api/admin/stats'),
  specialties: () => request<Specialty[]>('/api/clinic/specialties'),
  doctors: (params = '') => request<Doctor[]>(`/api/clinic/doctors${params}`),
  doctor: (id: number) => request<Doctor>(`/api/clinic/doctors/${id}`),
  appointments: () => request<Appointment[]>('/api/appointments'),
  createAppointment: (payload: {
    doctor_id: number
    appointment_date: string
    appointment_time: string
    patient_name: string
    patient_email: string
    phone: string
    symptoms: string
  }) => request<Appointment>('/api/appointments', { method: 'POST', body: JSON.stringify(payload) }),
  updateAppointmentStatus: (id: number, payload: { status: string; admin_note: string }) =>
    request<Appointment>(`/api/appointments/${id}/status`, { method: 'PATCH', body: JSON.stringify(payload) }),
}

export function money(value: number): string {
  return new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(value)
}
