import { createStore } from 'vuex'
import axios from 'axios'

const API_URL = 'http://localhost:5000/api'

// Configure axios defaults
axios.defaults.baseURL = API_URL

// Add token to all requests
axios.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

export default createStore({
  state: {
    user: JSON.parse(localStorage.getItem('user')) || null,
    token: localStorage.getItem('token') || null,
    doctors: [],
    patients: [],
    appointments: [],
    departments: []
  },
  
  getters: {
    isAuthenticated: state => !!state.token,
    currentUser: state => state.user,
    userRole: state => state.user?.role || null,
    isAdmin: state => state.user?.role === 'admin',
    isDoctor: state => state.user?.role === 'doctor',
    isPatient: state => state.user?.role === 'patient'
  },
  
  mutations: {
    SET_USER(state, user) {
      state.user = user
      localStorage.setItem('user', JSON.stringify(user))
    },
    SET_TOKEN(state, token) {
      state.token = token
      localStorage.setItem('token', token)
    },
    LOGOUT(state) {
      state.user = null
      state.token = null
      localStorage.removeItem('user')
      localStorage.removeItem('token')
    },
    SET_DOCTORS(state, doctors) {
      state.doctors = doctors
    },
    SET_PATIENTS(state, patients) {
      state.patients = patients
    },
    SET_APPOINTMENTS(state, appointments) {
      state.appointments = appointments
    },
    SET_DEPARTMENTS(state, departments) {
      state.departments = departments
    }
  },
  
  actions: {
    async login({ commit }, credentials) {
      try {
        const response = await axios.post('/login', credentials)
        commit('SET_TOKEN', response.data.token)
        commit('SET_USER', response.data.user)
        return response.data
      } catch (error) {
        throw error.response?.data?.message || 'Login failed'
      }
    },
    
    async register({ commit }, userData) {
      try {
        const response = await axios.post('/register', userData)
        return response.data
      } catch (error) {
        throw error.response?.data?.message || 'Registration failed'
      }
    },
    
    logout({ commit }) {
      commit('LOGOUT')
    },
    
    async fetchDoctors({ commit }) {
      try {
        const response = await axios.get('/admin/doctors')
        commit('SET_DOCTORS', response.data)
        return response.data
      } catch (error) {
        throw error
      }
    },
    
    async fetchAppointments({ commit, state }) {
      try {
        let response
        if (state.user.role === 'admin') {
          response = await axios.get('/admin/appointments')
        } else if (state.user.role === 'patient') {
          response = await axios.get('/patient/appointments')
        } else if (state.user.role === 'doctor') {
          response = await axios.get('/doctor/dashboard')
          commit('SET_APPOINTMENTS', response.data.upcoming_appointments)
          return response.data
        }
        commit('SET_APPOINTMENTS', response.data)
        return response.data
      } catch (error) {
        throw error
      }
    },
    
    async fetchDepartments({ commit }) {
      try {
        const response = await axios.get('/departments')
        commit('SET_DEPARTMENTS', response.data)
        return response.data
      } catch (error) {
        throw error
      }
    }
  }
})