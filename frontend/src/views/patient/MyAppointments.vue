<template>
  <div class="container mt-4">
    <h2 class="mb-4">
      <i class="bi bi-calendar-event"></i> My Appointments
    </h2>

    <AlertMessage 
      v-if="alertMessage" 
      :type="alertType" 
      :message="alertMessage" 
      @close="alertMessage = null" 
    />

    <LoadingSpinner v-if="loading" />

    <div v-else class="card border-0 shadow-sm">
      <div class="card-body">
        <div v-if="appointments.length === 0" class="text-center text-muted py-5">
          <i class="bi bi-calendar-x fs-1"></i>
          <p class="mt-3">No appointments found</p>
          <router-link to="/patient/book-appointment" class="btn btn-primary">
            <i class="bi bi-calendar-plus"></i> Book Your First Appointment
          </router-link>
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover">
            <thead class="table-light">
              <tr>
                <th>Doctor</th>
                <th>Date</th>
                <th>Time</th>
                <th>Status</th>
                <th>Reason</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="appointment in appointments" :key="appointment.id">
                <td>{{ appointment.doctor_name }}</td>
                <td>{{ formatDate(appointment.date) }}</td>
                <td>{{ appointment.time }}</td>
                <td>
                  <span 
                    class="badge" 
                    :class="{
                      'bg-success': appointment.status === 'completed',
                      'bg-warning': appointment.status === 'booked',
                      'bg-danger': appointment.status === 'cancelled'
                    }"
                  >
                    {{ appointment.status }}
                  </span>
                </td>
                <td>{{ appointment.reason }}</td>
                <td>
                  <div class="btn-group" v-if="appointment.status === 'booked'">
                    <button 
                      class="btn btn-sm btn-warning" 
                      @click="openRescheduleModal(appointment)"
                    >
                      <i class="bi bi-calendar-event"></i>
                    </button>
                    <button 
                      class="btn btn-sm btn-danger" 
                      @click="cancelAppointment(appointment.id)"
                    >
                      <i class="bi bi-x-circle"></i>
                    </button>
                  </div>
                  <button 
                    v-if="appointment.status === 'completed'" 
                    class="btn btn-sm btn-info"
                    @click="viewTreatment(appointment)"
                  >
                    <i class="bi bi-file-medical"></i> View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Reschedule Modal -->
    <div class="modal" :class="{ show: showRescheduleModal }" :style="{ display: showRescheduleModal ? 'block' : 'none' }">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Reschedule Appointment</h5>
            <button type="button" class="btn-close" @click="closeRescheduleModal"></button>
          </div>
          <form @submit.prevent="rescheduleAppointment">
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label">New Date *</label>
                <input 
                  type="date" 
                  class="form-control" 
                  v-model="rescheduleForm.date" 
                  :min="today"
                  @change="fetchAvailableSlots"
                  required
                >
                <small class="text-muted">Select a new date to see available time slots</small>
              </div>

              <!-- Loading Slots -->
              <div v-if="loadingSlots" class="text-center py-3">
                <div class="spinner-border spinner-border-sm" role="status">
                  <span class="visually-hidden">Loading slots...</span>
                </div>
                <p class="mt-2 text-muted">Loading available time slots...</p>
              </div>

              <!-- No Slots Available -->
              <div v-else-if="rescheduleForm.date && availableSlots.length === 0 && !loadingSlots" class="alert alert-warning">
                <i class="bi bi-exclamation-triangle"></i> 
                Doctor is not available on this date. Please select another date.
                <div class="small mt-2">
                  <strong>Selected date:</strong> {{ formatDate(rescheduleForm.date) }}
                </div>
              </div>

              <!-- Available Slots -->
              <div v-else-if="rescheduleForm.date && availableSlots.length > 0" class="mb-3">
                <label class="form-label">Select Time Slot *</label>
                <div class="row g-2">
                  <div 
                    v-for="slot in availableSlots" 
                    :key="slot.time" 
                    class="col-4 col-md-3"
                  >
                    <button
                      type="button"
                      class="btn w-100"
                      :class="{
                        'btn-success': slot.available && rescheduleForm.time === slot.time,
                        'btn-outline-success': slot.available && rescheduleForm.time !== slot.time,
                        'btn-secondary': !slot.available
                      }"
                      :disabled="!slot.available"
                      @click="selectTimeSlot(slot.time)"
                    >
                      {{ slot.time }}
                      <br>
                      <small v-if="!slot.available" class="text-muted">
                        Full ({{ slot.booked }}/{{ slot.max }})
                      </small>
                      <small v-else class="text-muted">
                        ({{ slot.booked }}/{{ slot.max }})
                      </small>
                    </button>
                  </div>
                </div>
                <small class="text-muted mt-2 d-block">
                  <i class="bi bi-info-circle"></i> Green slots are available. Grey slots are fully booked.
                </small>
              </div>

              <!-- Manual Time Input (Fallback) -->
              <div v-if="!rescheduleForm.date" class="alert alert-info">
                <i class="bi bi-info-circle"></i> Please select a date first to see available time slots.
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" @click="closeRescheduleModal">Cancel</button>
              <button 
                type="submit" 
                class="btn btn-primary" 
                :disabled="saving || !rescheduleForm.time || !rescheduleForm.date"
              >
                <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                {{ saving ? 'Rescheduling...' : 'Reschedule' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
    <div class="modal-backdrop" :class="{ show: showRescheduleModal }" v-if="showRescheduleModal"></div>

    <!-- Treatment Details Modal -->
    <div class="modal" :class="{ show: showTreatmentModal }" :style="{ display: showTreatmentModal ? 'block' : 'none' }">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Treatment Details</h5>
            <button type="button" class="btn-close" @click="closeTreatmentModal"></button>
          </div>
          <div class="modal-body">
            <div v-if="selectedTreatment">
              <p><strong>Date:</strong> {{ formatDate(selectedTreatment.date) }}</p>
              <hr>
              <h6>Diagnosis:</h6>
              <p>{{ selectedTreatment.diagnosis || 'N/A' }}</p>
              <h6>Prescription:</h6>
              <p>{{ selectedTreatment.prescription || 'N/A' }}</p>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeTreatmentModal">Close</button>
          </div>
        </div>
      </div>
    </div>
    <div class="modal-backdrop" :class="{ show: showTreatmentModal }" v-if="showTreatmentModal"></div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import AlertMessage from '../../components/AlertMessage.vue'

export default {
  name: 'MyAppointments',
  components: {
    LoadingSpinner,
    AlertMessage
  },
  setup() {
    const loading = ref(true)
    const saving = ref(false)
    const loadingSlots = ref(false)
    const appointments = ref([])
    const availableSlots = ref([])
    const showRescheduleModal = ref(false)
    const showTreatmentModal = ref(false)
    const selectedAppointment = ref(null)
    const selectedTreatment = ref(null)
    const alertMessage = ref(null)
    const alertType = ref('success')

    const rescheduleForm = ref({
      date: '',
      time: ''
    })

    const today = computed(() => {
      const date = new Date()
      return date.toISOString().split('T')[0]
    })

    const fetchAppointments = async () => {
      try {
        const response = await axios.get('/patient/appointments')
        appointments.value = response.data
      } catch (error) {
        console.error('Error fetching appointments:', error)
        alertType.value = 'danger'
        alertMessage.value = 'Failed to load appointments'
      } finally {
        loading.value = false
      }
    }

    const fetchAvailableSlots = async () => {
      if (!rescheduleForm.value.date || !selectedAppointment.value) return

      loadingSlots.value = true
      availableSlots.value = []
      rescheduleForm.value.time = '' // Reset selected time

      try {
        // Get the doctor_id from the appointments list
        const appointment = appointments.value.find(a => a.id === selectedAppointment.value.id)
        
        if (!appointment) {
          throw new Error('Appointment not found')
        }

        const response = await axios.get(
          `/doctor/${appointment.doctor_id}/available-slots`,
          {
            params: { 
              date: rescheduleForm.value.date,
              exclude_appointment_id: selectedAppointment.value.id  // Exclude current appointment
            }
          }
        )
        availableSlots.value = response.data.slots || []
        
        if (availableSlots.value.length === 0) {
          alertType.value = 'warning'
          alertMessage.value = 'No slots available for the selected date'
        } else {
          // Clear any previous error messages when slots are successfully loaded
          if (alertType.value === 'warning' || alertType.value === 'danger') {
            alertMessage.value = null
          }
        }
      } catch (error) {
        console.error('Error fetching slots:', error)
        alertType.value = 'danger'
        alertMessage.value = error.response?.data?.message || 'Failed to load available time slots'
      } finally {
        loadingSlots.value = false
      }
    }

    const selectTimeSlot = (time) => {
      rescheduleForm.value.time = time
    }

    const openRescheduleModal = (appointment) => {
      selectedAppointment.value = appointment
      rescheduleForm.value = {
        date: appointment.date,
        time: appointment.time
      }
      availableSlots.value = []
      showRescheduleModal.value = true
      
      // Don't fetch slots automatically - wait for user to change date
      // This prevents the error on modal open
      fetchAvailableSlots()
    }

    const closeRescheduleModal = () => {
      showRescheduleModal.value = false
      selectedAppointment.value = null
      availableSlots.value = []
      rescheduleForm.value = {
        date: '',
        time: ''
      }
    }

    const rescheduleAppointment = async () => {
      if (!rescheduleForm.value.time) {
        alertType.value = 'warning'
        alertMessage.value = 'Please select a time slot'
        return
      }

      saving.value = true
      try {
        await axios.put(
          `/patient/appointments/${selectedAppointment.value.id}`,
          rescheduleForm.value
        )
        alertType.value = 'success'
        alertMessage.value = 'Appointment rescheduled successfully'
        closeRescheduleModal()
        fetchAppointments()
      } catch (error) {
        alertType.value = 'danger'
        alertMessage.value = error.response?.data?.message || 'Failed to reschedule appointment'
      } finally {
        saving.value = false
      }
    }

    const cancelAppointment = async (appointmentId) => {
      if (confirm('Are you sure you want to cancel this appointment?')) {
        try {
          await axios.delete(`/patient/appointments/${appointmentId}`)
          alertType.value = 'success'
          alertMessage.value = 'Appointment cancelled successfully'
          fetchAppointments()
        } catch (error) {
          alertType.value = 'danger'
          alertMessage.value = 'Failed to cancel appointment'
        }
      }
    }

    const viewTreatment = (appointment) => {
      selectedTreatment.value = appointment
      showTreatmentModal.value = true
    }

    const closeTreatmentModal = () => {
      showTreatmentModal.value = false
      selectedTreatment.value = null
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
      fetchAppointments()
    })

    return {
      loading,
      saving,
      loadingSlots,
      appointments,
      availableSlots,
      showRescheduleModal,
      showTreatmentModal,
      selectedTreatment,
      today,
      alertMessage,
      alertType,
      rescheduleForm,
      openRescheduleModal,
      closeRescheduleModal,
      rescheduleAppointment,
      cancelAppointment,
      viewTreatment,
      closeTreatmentModal,
      formatDate,
      fetchAvailableSlots,
      selectTimeSlot
    }
  }
}
</script>

<style scoped>
.modal.show {
  display: block;
  background-color: rgba(0, 0, 0, 0.5);
}

.btn-outline-success:hover {
  background-color: #198754;
  color: white;
}

.time-slot-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 10px;
}
</style>