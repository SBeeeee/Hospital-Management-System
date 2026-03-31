<template>
  <div class="container mt-4">
    <h2 class="mb-4">
      <i class="bi bi-speedometer2"></i> Doctor Dashboard
    </h2>

    <LoadingSpinner v-if="loading" />

    <div v-else>
      <div class="row g-4 mb-4">
        <div class="col-md-4">
          <div class="card border-0 shadow-sm text-center h-100 bg-primary text-white">
            <div class="card-body">
              <i class="bi bi-calendar-check fs-1"></i>
              <h3 class="mt-3">{{ upcomingAppointments.length }}</h3>
              <p class="mb-0">Upcoming Appointments</p>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card border-0 shadow-sm text-center h-100 bg-warning text-white">
            <div class="card-body">
              <i class="bi bi-clock-history fs-1"></i>
              <h3 class="mt-3">{{ readyToComplete.length }}</h3>
              <p class="mb-0">Ready to Complete</p>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card border-0 shadow-sm text-center h-100 bg-success text-white">
            <div class="card-body">
              <i class="bi bi-people fs-1"></i>
              <h3 class="mt-3">{{ patients.length }}</h3>
              <p class="mb-0">Total Patients</p>
            </div>
          </div>
        </div>
      </div>

      <AlertMessage 
        v-if="alertMessage" 
        :type="alertType" 
        :message="alertMessage" 
        @close="alertMessage = null" 
      />

      <!-- Ready to Complete Section -->
      <div class="card border-0 shadow-sm mb-4" v-if="readyToComplete.length > 0">
        <div class="card-header bg-warning bg-opacity-25">
          <h5 class="mb-0">
            <i class="bi bi-exclamation-circle text-warning"></i> 
            Ready to Complete (Time Passed)
          </h5>
        </div>
        <div class="card-body">
          <div class="table-responsive">
            <table class="table table-hover">
              <thead class="table-light">
                <tr>
                  <th>Patient</th>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Reason</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="appointment in readyToComplete" :key="appointment.id" class="table-warning">
                  <td>{{ appointment.patient_name }}</td>
                  <td>{{ formatDate(appointment.date) }}</td>
                  <td>{{ appointment.time }}</td>
                  <td>{{ appointment.reason }}</td>
                  <td>
                    <button 
                      class="btn btn-sm btn-success" 
                      @click="openCompleteModal(appointment)"
                    >
                      <i class="bi bi-check-circle"></i> Complete Now
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Upcoming Appointments Section -->
      <div class="card border-0 shadow-sm mb-4">
        <div class="card-header bg-white">
          <h5 class="mb-0">
            <i class="bi bi-calendar-event"></i> 
            Upcoming Appointments (Next 7 Days)
          </h5>
        </div>
        <div class="card-body">
          <div v-if="upcomingAppointments.length === 0" class="text-center text-muted py-4">
            <i class="bi bi-calendar-x fs-1"></i>
            <p class="mt-3">No upcoming appointments</p>
          </div>
          <div v-else class="table-responsive">
            <table class="table table-hover">
              <thead class="table-light">
                <tr>
                  <th>Patient</th>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Reason</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="appointment in upcomingAppointments" :key="appointment.id">
                  <td>{{ appointment.patient_name }}</td>
                  <td>{{ formatDate(appointment.date) }}</td>
                  <td>{{ appointment.time }}</td>
                  <td>{{ appointment.reason }}</td>
                  <td>
                    <span class="badge bg-info">
                      <i class="bi bi-clock"></i> Scheduled
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- My Patients Section -->
      <div class="card border-0 shadow-sm">
        <div class="card-header bg-white">
          <h5 class="mb-0">
            <i class="bi bi-people"></i> My Patients
          </h5>
        </div>
        <div class="card-body">
          <div v-if="patients.length === 0" class="text-center text-muted py-4">
            <i class="bi bi-person-x fs-1"></i>
            <p class="mt-3">No patients yet</p>
          </div>
          <div v-else class="list-group">
            <router-link
              v-for="patient in patients"
              :key="patient.id"
              :to="`/doctor/patient/${patient.id}`"
              class="list-group-item list-group-item-action"
            >
              <div class="d-flex justify-content-between align-items-center">
                <div>
                  <h6 class="mb-1">{{ patient.name }}</h6>
                  <small class="text-muted">{{ patient.phone }}</small>
                </div>
                <i class="bi bi-chevron-right"></i>
              </div>
            </router-link>
          </div>
        </div>
      </div>
    </div>

    <!-- Complete Appointment Modal -->
    <div class="modal" :class="{ show: showCompleteModal }" :style="{ display: showCompleteModal ? 'block' : 'none' }">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header bg-success text-white">
            <h5 class="modal-title">
              <i class="bi bi-check-circle"></i> Complete Appointment
            </h5>
            <button type="button" class="btn-close btn-close-white" @click="closeCompleteModal"></button>
          </div>
          <form @submit.prevent="completeAppointment">
            <div class="modal-body">
              <div v-if="selectedAppointment" class="alert alert-info mb-3">
                <strong>Patient:</strong> {{ selectedAppointment.patient_name }}<br>
                <strong>Date:</strong> {{ formatDate(selectedAppointment.date) }}<br>
                <strong>Time:</strong> {{ selectedAppointment.time }}
              </div>

              <div class="mb-3">
                <label class="form-label">Diagnosis *</label>
                <textarea 
                  class="form-control" 
                  v-model="treatmentForm.diagnosis" 
                  rows="3" 
                  placeholder="Enter diagnosis details..."
                  required
                ></textarea>
              </div>
              <div class="mb-3">
                <label class="form-label">Prescription *</label>
                <textarea 
                  class="form-control" 
                  v-model="treatmentForm.prescription" 
                  rows="3" 
                  placeholder="Enter prescription and medication details..."
                  required
                ></textarea>
              </div>
              <div class="mb-3">
                <label class="form-label">Additional Notes</label>
                <textarea 
                  class="form-control" 
                  v-model="treatmentForm.notes" 
                  rows="2"
                  placeholder="Any additional notes or observations..."
                ></textarea>
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" @click="closeCompleteModal">
                <i class="bi bi-x-circle"></i> Cancel
              </button>
              <button type="submit" class="btn btn-success" :disabled="saving">
                <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                <i v-else class="bi bi-check-circle"></i>
                {{ saving ? 'Completing...' : 'Complete Appointment' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
    <div class="modal-backdrop" :class="{ show: showCompleteModal }" v-if="showCompleteModal"></div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import AlertMessage from '../../components/AlertMessage.vue'

export default {
  name: 'DoctorDashboard',
  components: {
    LoadingSpinner,
    AlertMessage
  },
  setup() {
    const loading = ref(true)
    const saving = ref(false)
    const allAppointments = ref([])
    const patients = ref([])
    const showCompleteModal = ref(false)
    const selectedAppointment = ref(null)
    const alertMessage = ref(null)
    const alertType = ref('success')

    const treatmentForm = ref({
      diagnosis: '',
      prescription: '',
      notes: ''
    })

    // Helper function to check if appointment time has passed
    const hasTimePassed = (appointment) => {
      const appointmentDateTime = new Date(`${appointment.date}T${appointment.time}`)
      const now = new Date()
      return appointmentDateTime <= now
    }

    // Computed: Appointments that are ready to complete (time has passed)
    const readyToComplete = computed(() => {
      return allAppointments.value.filter(apt => hasTimePassed(apt))
    })

    // Computed: Upcoming appointments (time has not passed yet)
    const upcomingAppointments = computed(() => {
      return allAppointments.value.filter(apt => !hasTimePassed(apt))
    })

    const fetchDashboardData = async () => {
      try {
        const response = await axios.get('/doctor/dashboard')
        allAppointments.value = response.data.upcoming_appointments
        patients.value = response.data.patients
      } catch (error) {
        console.error('Error fetching dashboard data:', error)
        alertType.value = 'danger'
        alertMessage.value = 'Failed to load dashboard data'
      } finally {
        loading.value = false
      }
    }

    const openCompleteModal = (appointment) => {
      selectedAppointment.value = appointment
      treatmentForm.value = {
        diagnosis: '',
        prescription: '',
        notes: ''
      }
      showCompleteModal.value = true
    }

    const closeCompleteModal = () => {
      showCompleteModal.value = false
      selectedAppointment.value = null
      treatmentForm.value = {
        diagnosis: '',
        prescription: '',
        notes: ''
      }
    }

    const completeAppointment = async () => {
      saving.value = true
      try {
        await axios.post(
          `/doctor/appointments/${selectedAppointment.value.id}/complete`,
          treatmentForm.value
        )
        alertType.value = 'success'
        alertMessage.value = 'Appointment completed successfully!'
        closeCompleteModal()
        fetchDashboardData()
      } catch (error) {
        alertType.value = 'danger'
        alertMessage.value = error.response?.data?.message || 'Failed to complete appointment'
      } finally {
        saving.value = false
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

    onMounted(() => {
      fetchDashboardData()
    })

    return {
      loading,
      saving,
      readyToComplete,
      upcomingAppointments,
      patients,
      showCompleteModal,
      alertMessage,
      alertType,
      treatmentForm,
      selectedAppointment,
      openCompleteModal,
      closeCompleteModal,
      completeAppointment,
      formatDate
    }
  }
}
</script>

<style scoped>
.modal.show {
  display: block;
  background-color: rgba(0, 0, 0, 0.5);
}

.table-warning {
  --bs-table-bg: #fff3cd;
}

.bg-warning.bg-opacity-25 {
  background-color: rgba(255, 193, 7, 0.25) !important;
}
</style>