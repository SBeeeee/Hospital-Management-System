import axios from 'axios'

const API_URL = 'http://localhost:5000/api'

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add token to requests
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// Handle response errors
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default {
  // Auth
  login(credentials) {
    return api.post('/login', credentials)
  },
  register(userData) {
    return api.post('/register', userData)
  },
  logout() {
    return api.post('/logout')
  },

  // Admin
  getAdminDashboard() {
    return api.get('/admin/dashboard')
  },
  getDoctors(search = '') {
    return api.get('/admin/doctors', { params: { search } })
  },
  addDoctor(doctorData) {
    return api.post('/admin/doctors', doctorData)
  },
  updateDoctor(id, doctorData) {
    return api.put(`/admin/doctors/${id}`, doctorData)
  },
  deleteDoctor(id) {
    return api.delete(`/admin/doctors/${id}`)
  },
  getPatients(search = '') {
    return api.get('/admin/patients', { params: { search } })
  },
  getPatient(id) {
    return api.get(`/admin/patients/${id}`)
  },
  updatePatient(id, patientData) {
    return api.put(`/admin/patients/${id}`, patientData)
  },
  deletePatient(id) {
    return api.delete(`/admin/patients/${id}`)
  },
  getAllAppointments(filters = {}) {
    return api.get('/admin/appointments', { params: filters })
  },

  // Doctor
  getDoctorDashboard() {
    return api.get('/doctor/dashboard')
  },
  getDoctorAppointments(filters = {}) {
    return api.get('/doctor/appointments', { params: filters })
  },
  getDoctorAvailability() {
    return api.get('/doctor/availability')
  },
  setDoctorAvailability(availability) {
    return api.post('/doctor/availability', availability)
  },
  completeAppointment(appointmentId) {
    return api.put(`/doctor/appointment/${appointmentId}/complete`)
  },
  addTreatment(treatmentData) {
    return api.post('/doctor/treatment', treatmentData)
  },
  getDoctorPatients() {
    return api.get('/doctor/patients')
  },

  // Patient
  getPatientDashboard() {
    return api.get('/patient/dashboard')
  },
  getPatientProfile() {
    return api.get('/patient/profile')
  },
  updatePatientProfile(profileData) {
    return api.put('/patient/profile', profileData)
  },
  getPatientAppointments() {
    return api.get('/patient/appointments')
  },
  bookAppointment(appointmentData) {
    return api.post('/patient/appointments', appointmentData)
  },
  rescheduleAppointment(id, appointmentData) {
    return api.put(`/patient/appointments/${id}`, appointmentData)
  },
  cancelAppointment(id) {
    return api.delete(`/patient/appointments/${id}`)
  },
  getTreatmentHistory() {
    return api.get('/patient/treatment-history')
  },
  exportTreatmentCSV() {
    return api.post('/patient/export-csv')
  },
  getExportStatus(taskId) {
    return api.get(`/patient/export-status/${taskId}`)
  },
  downloadCSV(taskId) {
    return api.get(`/patient/download-csv/${taskId}`, { responseType: 'blob' })
  },

  // Common
  getDepartments() {
    return api.get('/departments')
  },
  createDepartment(departmentData) {
    return api.post('/departments', departmentData)
  },
  searchDoctors(params = {}) {
    return api.get('/doctors', { params })
  },
  getDoctor(id) {
    return api.get(`/doctors/${id}`)
  },
  getSpecializations() {
    return api.get('/specializations')
  }
}