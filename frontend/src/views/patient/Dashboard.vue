<template>
  <div class="container mt-4">
    <h2 class="mb-4">
      <i class="bi bi-speedometer2"></i> Patient Dashboard
    </h2>

    <LoadingSpinner v-if="loading" />

    <div v-else>
      <!-- Departments Section - Group by Specialization -->
      <div class="card border-0 shadow-sm mb-4">
        <div class="card-header bg-primary text-white">
          <h5 class="mb-0">
            <i class="bi bi-hospital"></i> Departments 
          </h5>
        </div>
        <div class="card-body">
          <div v-if="Object.keys(doctorsBySpecialization).length === 0" class="text-center text-muted py-4">
            <i class="bi bi-info-circle fs-1"></i>
            <p class="mt-2">No departments available</p>
          </div>
          <div v-else class="row g-3">
            <div 
              v-for="(doctorList, specialization) in doctorsBySpecialization" 
              :key="specialization" 
              class="col-md-4"
            >
              <div class="card h-100 border-primary dept-card">
                <div class="card-body">
                  <div class="text-center mb-3">
                    <i class="bi bi-hospital-fill fs-1 text-primary"></i>
                    <h6 class="mt-2 mb-0 fw-bold">{{ specialization }}</h6>
                  </div>
                  <hr>
                  <div class="doctors-list">
                    <p class="small text-muted mb-2">
                      <strong>Doctors ({{ doctorList.length }}):</strong>
                    </p>
                    <ul class="list-unstyled mb-0">
                      <li 
                        v-for="doctor in doctorList" 
                        :key="doctor.id"
                        class="mb-2"
                      >
                        <i class="bi bi-person-circle text-primary"></i>
                        Dr. {{ doctor.name }}
                        <span class="badge bg-light text-dark ms-1">{{ doctor.experience }}y</span>
                      </li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- All Doctors Section - Original Display -->
      <div class="card border-0 shadow-sm mb-4">
        <div class="card-header bg-success text-white">
          <h5 class="mb-0">Available Doctors</h5>
        </div>
        <div class="card-body">
          <div class="row g-3">
            <div 
              v-for="doctor in doctors" 
              :key="doctor.id" 
              class="col-md-6"
            >
              <div class="card h-100 border">
                <div class="card-body">
                  <div class="d-flex justify-content-between align-items-start mb-3">
                    <div class="flex-grow-1">
                      <h5 class="mb-1">{{ doctor.name }}</h5>
                      <span class="badge bg-info mb-2">{{ doctor.specialization }}</span>
                      <p class="mb-2 small text-muted">
                        <i class="bi bi-briefcase"></i> {{ doctor.experience }} years experience
                      </p>
                    </div>
                    <router-link 
                      to="/patient/book-appointment" 
                      class="btn btn-sm btn-primary"
                    >
                      <i class="bi bi-calendar-plus"></i> Book
                    </router-link>
                  </div>
                  
                  <!-- Availability Schedule -->
                  <div v-if="getAvailabilitySchedule(doctor.availability).length > 0" class="mt-2">
                    <h6 class="small fw-bold text-muted mb-2">
                      <i class="bi bi-clock"></i> Available Times:
                    </h6>
                    <div class="availability-list">
                      <div 
                        v-for="(schedule, index) in getAvailabilitySchedule(doctor.availability)" 
                        :key="index"
                        class="small mb-1 p-2 bg-light rounded"
                      >
                        <strong>{{ schedule.date }}</strong>: 
                        {{ schedule.startTime }} - {{ schedule.endTime }}
                        <span class="text-muted">({{ schedule.slotDuration }} min slots)</span>
                      </div>
                    </div>
                  </div>
                  <div v-else class="small text-muted">
                    <i class="bi bi-info-circle"></i> No availability set yet
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Upcoming Appointments Section -->
      <div class="card border-0 shadow-sm">
        <div class="card-header bg-warning text-white">
          <h5 class="mb-0">My Upcoming Appointments</h5>
        </div>
        <div class="card-body">
          <div v-if="upcomingAppointments.length === 0" class="text-center text-muted py-4">
            No upcoming appointments
          </div>
          <div v-else class="table-responsive">
            <table class="table table-hover">
              <thead class="table-light">
                <tr>
                  <th>Doctor</th>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="appointment in upcomingAppointments" :key="appointment.id">
                  <td>{{ appointment.doctor_name }}</td>
                  <td>{{ formatDate(appointment.date) }}</td>
                  <td>{{ appointment.time }}</td>
                  <td>
                    <span class="badge bg-warning">{{ appointment.status }}</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

export default {
  name: 'PatientDashboard',
  components: {
    LoadingSpinner
  },
  setup() {
    const loading = ref(true)
    const departments = ref([])
    const doctors = ref([])
    const upcomingAppointments = ref([])

    // Group doctors by specialization
    const doctorsBySpecialization = computed(() => {
      const grouped = {}
      doctors.value.forEach(doctor => {
        const spec = doctor.specialization || 'General'
        if (!grouped[spec]) {
          grouped[spec] = []
        }
        grouped[spec].push(doctor)
      })
      return grouped
    })

    const fetchDashboardData = async () => {
      try {
        const response = await axios.get('/patient/dashboard')
        departments.value = response.data.departments
        doctors.value = response.data.doctors
        upcomingAppointments.value = response.data.upcoming_appointments
      } catch (error) {
        console.error('Error fetching dashboard data:', error)
      } finally {
        loading.value = false
      }
    }

    const formatDate = (dateString) => {
      const date = new Date(dateString)
      return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric' 
      })
    }

    const getAvailabilitySchedule = (availability) => {
      if (!availability) return []
      
      try {
        const availData = typeof availability === 'string' 
          ? JSON.parse(availability) 
          : availability

        const schedules = []
        for (const [date, schedule] of Object.entries(availData)) {
          if (schedule.isAvailable) {
            schedules.push({
              date: formatDate(date),
              startTime: schedule.startTime,
              endTime: schedule.endTime,
              slotDuration: schedule.slotDuration || 30
            })
          }
        }
        
        return schedules.slice(0, 3)
      } catch (error) {
        console.error('Error parsing availability:', error)
        return []
      }
    }

    onMounted(() => {
      fetchDashboardData()
    })

    return {
      loading,
      departments,
      doctors,
      upcomingAppointments,
      doctorsBySpecialization,
      formatDate,
      getAvailabilitySchedule
    }
  }
}
</script>

<style scoped>
.availability-list {
  max-height: 180px;
  overflow-y: auto;
}

.availability-list::-webkit-scrollbar {
  width: 5px;
}

.availability-list::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.availability-list::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 5px;
}

.card {
  transition: transform 0.2s;
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.dept-card {
  background: linear-gradient(135deg, #ffffff 0%, #f0f8ff 100%);
}

.doctors-list {
  max-height: 200px;
  overflow-y: auto;
}

.doctors-list::-webkit-scrollbar {
  width: 5px;
}

.doctors-list::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.doctors-list::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 5px;
}
</style>