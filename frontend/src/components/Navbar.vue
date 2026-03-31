<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
    <div class="container-fluid">
      <router-link class="navbar-brand" to="/">
        <i class="bi bi-hospital"></i> Hospital Management
      </router-link>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav me-auto">
          <!-- Admin Links -->
          <template v-if="isAdmin">
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/dashboard">
                <i class="bi bi-speedometer2"></i> Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/doctors">
                <i class="bi bi-person-badge"></i> Doctors
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/appointments">
                <i class="bi bi-calendar-check"></i> Appointments
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/search">
                <i class="bi bi-search"></i> Search
              </router-link>
            </li>
          </template>

          <!-- Doctor Links -->
          <template v-if="isDoctor">
            <li class="nav-item">
              <router-link class="nav-link" to="/doctor/dashboard">
                <i class="bi bi-speedometer2"></i> Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/doctor/availability">
                <i class="bi bi-calendar-week"></i> Availability
              </router-link>
            </li>
          </template>

          <!-- Patient Links -->
          <template v-if="isPatient">
            <li class="nav-item">
              <router-link class="nav-link" to="/patient/dashboard">
                <i class="bi bi-speedometer2"></i> Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/patient/book-appointment">
                <i class="bi bi-calendar-plus"></i> Book Appointment
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/patient/appointments">
                <i class="bi bi-calendar-event"></i> My Appointments
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/patient/profile">
                <i class="bi bi-person-circle"></i> Profile
              </router-link>
            </li>
          </template>
        </ul>

        <div class="d-flex align-items-center">
          <span class="text-white me-3">
            <i class="bi bi-person"></i> {{ currentUser?.username }}
            <span class="badge bg-light text-primary ms-2">{{ currentUser?.role }}</span>
          </span>
          <button class="btn btn-outline-light" @click="handleLogout">
            <i class="bi bi-box-arrow-right"></i> Logout
          </button>
        </div>
      </div>
    </div>
  </nav>
</template>

<script>
import { computed } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'

export default {
  name: 'Navbar',
  setup() {
    const store = useStore()
    const router = useRouter()

    const currentUser = computed(() => store.getters.currentUser)
    const isAdmin = computed(() => store.getters.isAdmin)
    const isDoctor = computed(() => store.getters.isDoctor)
    const isPatient = computed(() => store.getters.isPatient)

    const handleLogout = () => {
      store.dispatch('logout')
      router.push('/login')
    }

    return {
      currentUser,
      isAdmin,
      isDoctor,
      isPatient,
      handleLogout
    }
  }
}
</script>