export type User = {
  id: number
  email: string
  full_name: string
  phone: string
  role: 'admin' | 'patient' | 'doctor'
  is_active: boolean
  created_at: string
}

export type Specialty = {
  id: number
  name: string
  description: string
  icon: string
  created_at: string
}

export type Doctor = {
  id: number
  specialty_id: number
  name: string
  title: string
  avatar_url: string
  room: string
  bio: string
  years_experience: number
  consultation_fee: number
  rating: number
  available_days: string
  is_active: boolean
  created_at: string
  specialty: Specialty
}

export type Appointment = {
  id: number
  patient_user_id: number
  patient_name: string
  patient_email: string
  phone: string
  doctor_id: number
  doctor_name: string
  specialty_name: string
  room: string
  appointment_date: string
  appointment_time: string
  symptoms: string
  status: 'pending' | 'confirmed' | 'completed' | 'cancelled'
  consultation_fee: number
  admin_note: string
  created_at: string
}

export type Stats = {
  users: number
  admins: number
  patients: number
  doctors: number
  specialties: number
  active_doctors: number
  appointments: number
  pending_appointments: number
  confirmed_appointments: number
  revenue_expected: number
}
