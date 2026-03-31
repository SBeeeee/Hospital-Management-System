import { createRouter, createWebHistory } from 'vue-router'
import store from '../store'

// Home
import Home from '../views/Home.vue'

// Auth Components
import Login from '../views/auth/Login.vue'
import Register from '../views/auth/Register.vue'

// Admin Components
import AdminDashboard from '../views/admin/Dashboard.vue'
import DoctorManagement from '../views/admin/DoctorManagement.vue'
import AppointmentManagement from '../views/admin/AppointmentManagement.vue'
import SearchPage from '../views/admin/SearchPage.vue'

// Doctor Components
import DoctorDashboard from '../views/doctor/Dashboard.vue'
import PatientHistory from '../views/doctor/PatientHistory.vue'
import Availability from '../views/doctor/Availability.vue'

// Patient Components
import PatientDashboard from '../views/patient/Dashboard.vue'
import BookAppointment from '../views/patient/BookAppointment.vue'
import MyAppointments from '../views/patient/MyAppointments.vue'
import Profile from '../views/patient/Profile.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { guest: true }
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { guest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { guest: true }
  },
  // Admin Routes
  {
    path: '/admin/dashboard',
    name: 'AdminDashboard',
    component: AdminDashboard,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/doctors',
    name: 'DoctorManagement',
    component: DoctorManagement,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/appointments',
    name: 'AppointmentManagement',
    component: AppointmentManagement,
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/admin/search',
    name: 'SearchPage',
    component: SearchPage,
    meta: { requiresAuth: true, role: 'admin' }
  },
  // Doctor Routes
  {
    path: '/doctor/dashboard',
    name: 'DoctorDashboard',
    component: DoctorDashboard,
    meta: { requiresAuth: true, role: 'doctor' }
  },
  {
    path: '/doctor/patient/:id',
    name: 'PatientHistory',
    component: PatientHistory,
    meta: { requiresAuth: true, role: 'doctor' }
  },
  {
    path: '/doctor/availability',
    name: 'DoctorAvailability',
    component: Availability,
    meta: { requiresAuth: true, role: 'doctor' }
  },
  // Patient Routes
  {
    path: '/patient/dashboard',
    name: 'PatientDashboard',
    component: PatientDashboard,
    meta: { requiresAuth: true, role: 'patient' }
  },
  {
    path: '/patient/book-appointment',
    name: 'BookAppointment',
    component: BookAppointment,
    meta: { requiresAuth: true, role: 'patient' }
  },
  {
    path: '/patient/appointments',
    name: 'MyAppointments',
    component: MyAppointments,
    meta: { requiresAuth: true, role: 'patient' }
  },
  {
    path: '/patient/profile',
    name: 'Profile',
    component: Profile,
    meta: { requiresAuth: true, role: 'patient' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation Guard
router.beforeEach((to, from, next) => {
  const isAuthenticated = store.getters.isAuthenticated
  const userRole = store.getters.userRole

  if (to.meta.requiresAuth && !isAuthenticated) {
    // Redirect to login if trying to access protected route
    next('/login')
  } else if (to.meta.guest && isAuthenticated && to.path !== '/') {
    // Redirect authenticated users away from login/register, but allow home page
    if (userRole === 'admin') {
      next('/admin/dashboard')
    } else if (userRole === 'doctor') {
      next('/doctor/dashboard')
    } else if (userRole === 'patient') {
      next('/patient/dashboard')
    } else {
      next()
    }
  } else if (to.meta.role && to.meta.role !== userRole) {
    // Redirect if user doesn't have required role
    next('/login')
  } else {
    next()
  }
})

export default router