<template>
    <div class="container mt-4">
      <h2 class="mb-4">
        <i class="bi bi-speedometer2"></i> Admin Dashboard
      </h2>
  
      <LoadingSpinner v-if="loading" />
  
      <div v-else class="row g-4">
        <div class="col-md-3">
          <div class="card border-0 shadow-sm text-center h-100 bg-primary text-white">
            <div class="card-body">
              <i class="bi bi-person-badge fs-1"></i>
              <h3 class="mt-3">{{ stats.total_doctors }}</h3>
              <p class="mb-0">Total Doctors</p>
            </div>
          </div>
        </div>
  
        <div class="col-md-3">
          <div class="card border-0 shadow-sm text-center h-100 bg-success text-white">
            <div class="card-body">
              <i class="bi bi-people fs-1"></i>
              <h3 class="mt-3">{{ stats.total_patients }}</h3>
              <p class="mb-0">Total Patients</p>
            </div>
          </div>
        </div>
  
        <div class="col-md-3">
          <div class="card border-0 shadow-sm text-center h-100 bg-info text-white">
            <div class="card-body">
              <i class="bi bi-calendar-check fs-1"></i>
              <h3 class="mt-3">{{ stats.total_appointments }}</h3>
              <p class="mb-0">Total Appointments</p>
            </div>
          </div>
        </div>
  
        <div class="col-md-3">
          <div class="card border-0 shadow-sm text-center h-100 bg-warning text-white">
            <div class="card-body">
              <i class="bi bi-clock-history fs-1"></i>
              <h3 class="mt-3">{{ stats.upcoming_appointments }}</h3>
              <p class="mb-0">Upcoming</p>
            </div>
          </div>
        </div>
      </div>
  
      <div class="row mt-4">
        <div class="col-md-6">
          <div class="card border-0 shadow-sm">
            <div class="card-header bg-white">
              <h5 class="mb-0">Quick Actions</h5>
            </div>
            <div class="card-body">
              <div class="d-grid gap-2">
                <router-link to="/admin/doctors" class="btn btn-outline-primary">
                  <i class="bi bi-person-badge"></i> Manage Doctors
                </router-link>
                <router-link to="/admin/appointments" class="btn btn-outline-success">
                  <i class="bi bi-calendar-check"></i> View Appointments
                </router-link>
                <router-link to="/admin/search" class="btn btn-outline-info">
                  <i class="bi bi-search"></i> Search Records
                </router-link>
              </div>
            </div>
          </div>
        </div>
  
        <div class="col-md-6">
          <div class="card border-0 shadow-sm">
            <div class="card-header bg-white">
              <h5 class="mb-0">System Information</h5>
            </div>
            <div class="card-body">
              <p><strong>Admin:</strong> {{ currentUser?.username }}</p>
              <p><strong>Email:</strong> {{ currentUser?.email }}</p>
              <p><strong>Role:</strong> <span class="badge bg-primary">Administrator</span></p>
              <p class="mb-0"><strong>Last Login:</strong> {{ new Date().toLocaleString() }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script>
  import { ref, onMounted, computed } from 'vue'
  import { useStore } from 'vuex'
  import axios from 'axios'
  import LoadingSpinner from '../../components/LoadingSpinner.vue'
  
  export default {
    name: 'AdminDashboard',
    components: {
      LoadingSpinner
    },
    setup() {
      const store = useStore()
      const loading = ref(true)
      const stats = ref({
        total_doctors: 0,
        total_patients: 0,
        total_appointments: 0,
        upcoming_appointments: 0})

const currentUser = computed(() => store.getters.currentUser)

const fetchDashboardData = async () => {
  try {
    const response = await axios.get('/admin/dashboard')
    stats.value = response.data
  } catch (error) {
    console.error('Error fetching dashboard data:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchDashboardData()
})

return {
  loading,
  stats,
  currentUser
}
}
}
</script>

<style scoped>
.card {
transition: transform 0.2s;
}

.card:hover {
transform: translateY(-5px);
}
</style>