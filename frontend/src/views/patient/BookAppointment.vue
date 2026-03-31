<template>
  <div class="container mt-4">
    <h2 class="mb-4">
      <i class="bi bi-calendar-plus"></i> Book Appointment
    </h2>

    <div class="row">
      <div class="col-md-8">
        <div class="card border-0 shadow-sm">
          <div class="card-body">
            <AlertMessage 
              v-if="alertMessage" 
              :type="alertType" 
              :message="alertMessage" 
              @close="alertMessage = null" 
            />

            <form @submit.prevent="bookAppointment">
              <div class="mb-3">
                <label class="form-label">Search Doctor by Specialization</label>
                <div class="input-group mb-3">
                  <input 
                    type="text" 
                    class="form-control" 
                    v-model="searchQuery" 
                    placeholder="e.g., Cardiologist, Orthopedic"
                    @keyup.enter="searchDoctors"
                  >
                  <button class="btn btn-primary" type="button" @click="searchDoctors">
                    <i class="bi bi-search"></i> Search
                  </button>
                </div>
              </div>

              <div class="mb-3">
                <label class="form-label">Select Doctor *</label>
                <select 
                  class="form-select" 
                  v-model="bookingForm.doctor_id" 
                  @change="onDoctorChange"
                  required
                >
                  <option value="">Choose a doctor...</option>
                  <option 
                    v-for="doctor in doctors" 
                    :key="doctor.id" 
                    :value="doctor.id"
                  >
                    {{ doctor.name }} - {{ doctor.specialization }} ({{ doctor.experience }} years exp.)
                  </option>
                </select>
              </div>

              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label">Appointment Date *</label>
                  <input 
                    type="date" 
                    class="form-control" 
                    v-model="bookingForm.date" 
                    :min="today"
                    :max="maxDate"
                    @change="onDateChange"
                    :disabled="!bookingForm.doctor_id"
                    required
                  >
                  <small v-if="!bookingForm.doctor_id" class="text-muted">
                    Please select a doctor first
                  </small>
                </div>

                <div class="col-md-6 mb-3">
                  <label class="form-label">Appointment Time *</label>
                  <select 
                    class="form-select" 
                    v-model="bookingForm.time" 
                    :disabled="!bookingForm.date || loadingSlots"
                    required
                  >
                    <option value="">
                      {{ loadingSlots ? 'Loading slots...' : 'Select a time slot' }}
                    </option>
                    <option 
                      v-for="slot in availableSlots" 
                      :key="slot.time" 
                      :value="slot.time"
                      :disabled="!slot.available"
                    >
                      {{ slot.time }} 
                      {{ slot.available ? `(${slot.max - slot.booked} slots left)` : '(Fully Booked)' }}
                    </option>
                  </select>
                  <small v-if="!bookingForm.date" class="text-muted">
                    Please select a date first
                  </small>
                  <small v-else-if="availableSlots.length === 0 && !loadingSlots" class="text-danger">
                    No available slots for this date
                  </small>
                </div>
              </div>

              <div class="mb-3">
                <label class="form-label">Reason for Visit *</label>
                <textarea 
                  class="form-control" 
                  v-model="bookingForm.reason" 
                  rows="3" 
                  required
                  placeholder="Describe your symptoms or reason for consultation"
                ></textarea>
              </div>

              <button 
                type="submit" 
                class="btn btn-primary" 
                :disabled="loading || !canBook"
              >
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                <i v-else class="bi bi-calendar-check"></i>
                {{ loading ? 'Booking...' : 'Book Appointment' }}
              </button>
            </form>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card border-0 shadow-sm bg-light mb-3">
          <div class="card-body">
            <h5 class="card-title"><i class="bi bi-info-circle"></i> Instructions</h5>
            <ul class="small">
              <li>Select a doctor based on your medical needs</li>
              <li>Choose a convenient date and time</li>
              <li>Only available time slots are shown</li>
              <li>Arrive 10 minutes before your appointment</li>
              <li>Bring any previous medical records</li>
              <li>You can reschedule or cancel from "My Appointments"</li>
            </ul>
          </div>
        </div>

        <!-- Doctor Availability Info -->
        <div v-if="selectedDoctorAvailability" class="card border-0 shadow-sm">
          <div class="card-body">
            <h6 class="card-title"><i class="bi bi-calendar-week"></i> Doctor's Availability</h6>
            <div v-if="Object.keys(selectedDoctorAvailability).length === 0" class="text-muted small">
              This doctor hasn't set their availability yet.
            </div>
            <div v-else>
              <div 
                v-for="(avail, date) in selectedDoctorAvailability" 
                :key="date"
                class="mb-2 pb-2 border-bottom"
              >
                <div class="small fw-bold">{{ formatDate(date) }}</div>
                <div class="small text-muted">
                  <i class="bi bi-clock"></i> {{ avail.startTime }} - {{ avail.endTime }}
                </div>
                <div class="small text-muted">
                  <i class="bi bi-hourglass-split"></i> {{ avail.slotDuration }} min slots
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import AlertMessage from '../../components/AlertMessage.vue'

export default {
  name: 'BookAppointment',
  components: {
    AlertMessage
  },
  setup() {
    const router = useRouter()
    const loading = ref(false)
    const loadingSlots = ref(false)
    const doctors = ref([])
    const searchQuery = ref('')
    const alertMessage = ref(null)
    const alertType = ref('success')
    const availableSlots = ref([])
    const selectedDoctorAvailability = ref(null)

    const bookingForm = ref({
      doctor_id: '',
      date: '',
      time: '',
      reason: ''
    })

    const today = computed(() => {
      const date = new Date()
      return date.toISOString().split('T')[0]
    })

    const maxDate = computed(() => {
      const date = new Date()
      date.setDate(date.getDate() + 7) // Only allow booking 7 days ahead
      return date.toISOString().split('T')[0]
    })

    const canBook = computed(() => {
      return bookingForm.value.doctor_id && 
             bookingForm.value.date && 
             bookingForm.value.time && 
             bookingForm.value.reason &&
             availableSlots.value.length > 0
    })

    const fetchDoctors = async () => {
      try {
        const response = await axios.get('/patient/dashboard')
        doctors.value = response.data.doctors
      } catch (error) {
        console.error('Error fetching doctors:', error)
      }
    }

    const searchDoctors = async () => {
      if (!searchQuery.value) {
        fetchDoctors()
        return
      }

      try {
        const response = await axios.get(`/search/doctors?specialization=${searchQuery.value}`)
        doctors.value = response.data
      } catch (error) {
        console.error('Error searching doctors:', error)
      }
    }

    const onDoctorChange = async () => {
      // Reset date and time when doctor changes
      bookingForm.value.date = ''
      bookingForm.value.time = ''
      availableSlots.value = []
      
      // Fetch doctor's availability
      if (bookingForm.value.doctor_id) {
        try {
          const response = await axios.get(`/doctor/${bookingForm.value.doctor_id}/availability`)
          const availabilityData = response.data.availability
          
          if (availabilityData) {
            selectedDoctorAvailability.value = typeof availabilityData === 'string' 
              ? JSON.parse(availabilityData) 
              : availabilityData
          } else {
            selectedDoctorAvailability.value = {}
          }
        } catch (error) {
          console.error('Error fetching doctor availability:', error)
          selectedDoctorAvailability.value = {}
        }
      }
    }

    const onDateChange = async () => {
  bookingForm.value.time = '';
  availableSlots.value = [];

  if (!bookingForm.value.doctor_id || !bookingForm.value.date) {
    return;
  }

  // Check if doctor is available on selected date
  if (selectedDoctorAvailability.value) {
    const dateAvailability = selectedDoctorAvailability.value[bookingForm.value.date];

    if (!dateAvailability || !dateAvailability.isAvailable) {
      alertType.value = 'warning';
      alertMessage.value = 'Doctor is not available on this date. Please select another date.';
      return;
    }
  }

  // Fetch available slots for this date
  loadingSlots.value = true;
  try {
    const response = await axios.get(
      `/doctor/${bookingForm.value.doctor_id}/available-slots?date=${bookingForm.value.date}`
    );
    availableSlots.value = response.data.slots || [];

    // 🔥 FILTER OUT PAST SLOTS IF DATE = TODAY
    if (bookingForm.value.date === today.value) {
      const now = new Date();
      const currentMinutes = now.getHours() * 60 + now.getMinutes();

      availableSlots.value = availableSlots.value.filter(slot => {
        const [hour, minute] = slot.time.split(':').map(Number);
        const slotMinutes = hour * 60 + minute;
        return slotMinutes > currentMinutes;
      });

      if (availableSlots.value.length === 0) {
        alertType.value = 'warning';
        alertMessage.value = 'No available slots left for today.';
      }
    }

  } catch (error) {
    console.error('Error fetching available slots:', error);
    alertType.value = 'danger';
    alertMessage.value = 'Failed to load available time slots';
  } finally {
    loadingSlots.value = false;
  }
};


    const formatDate = (dateStr) => {
      const date = new Date(dateStr)
      return date.toLocaleDateString('en-US', { 
        weekday: 'short', 
        month: 'short', 
        day: 'numeric' 
      })
    }

    const bookAppointment = async () => {
      loading.value = true
      alertMessage.value = null

      try {
        await axios.post('/patient/appointments', bookingForm.value)
        alertType.value = 'success'
        alertMessage.value = 'Appointment booked successfully!'
        
        setTimeout(() => {
          router.push('/patient/appointments')
        }, 2000)
      } catch (error) {
        alertType.value = 'danger'
        alertMessage.value = error.response?.data?.message || 'Failed to book appointment'
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      fetchDoctors()
    })

    return {
      loading,
      loadingSlots,
      doctors,
      searchQuery,
      bookingForm,
      today,
      maxDate,
      alertMessage,
      alertType,
      availableSlots,
      selectedDoctorAvailability,
      canBook,
      searchDoctors,
      bookAppointment,
      onDoctorChange,
      onDateChange,
      formatDate
    }
  }
}
</script>