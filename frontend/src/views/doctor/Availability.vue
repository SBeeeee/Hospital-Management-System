<template>
    <div class="container mt-4">
      <h2 class="mb-4">
        <i class="bi bi-calendar-week"></i> Manage Availability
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
          <div class="mb-4">
            <h5>Set Your Availability for Next 7 Days</h5>
            <p class="text-muted">
              Define your available time slots. Patients can only book appointments during these times.
            </p>
          </div>
  
          <form @submit.prevent="saveAvailability">
            <div v-for="day in next7Days" :key="day.date" class="mb-4 border-bottom pb-3">
              <div class="form-check mb-2">
                <input 
                  class="form-check-input" 
                  type="checkbox" 
                  :id="`available-${day.date}`"
                  v-model="availability[day.date].isAvailable"
                >
                <label class="form-check-label fw-bold" :for="`available-${day.date}`">
                  {{ day.label }} - {{ day.dateFormatted }}
                </label>
              </div>
  
              <div v-if="availability[day.date].isAvailable" class="ms-4">
                <div class="row">
                  <div class="col-md-3 mb-2">
                    <label class="form-label small">Start Time</label>
                    <input 
                      type="time" 
                      class="form-control form-control-sm" 
                      v-model="availability[day.date].startTime"
                      required
                    >
                  </div>
                  <div class="col-md-3 mb-2">
                    <label class="form-label small">End Time</label>
                    <input 
                      type="time" 
                      class="form-control form-control-sm" 
                      v-model="availability[day.date].endTime"
                      required
                    >
                  </div>
                  <div class="col-md-3 mb-2">
                    <label class="form-label small">Slot Duration (min)</label>
                    <select 
                      class="form-select form-control-sm" 
                      v-model="availability[day.date].slotDuration"
                    >
                      <option :value="15">15 minutes</option>
                      <option :value="30">30 minutes</option>
                      <option :value="45">45 minutes</option>
                      <option :value="60">60 minutes</option>
                    </select>
                  </div>
                  <div class="col-md-3 mb-2">
                    <label class="form-label small">Max Patients</label>
                    <input 
                      type="number" 
                      class="form-control form-control-sm" 
                      v-model="availability[day.date].maxPatients"
                      min="1"
                      max="20"
                    >
                  </div>
                </div>
                <div class="row">
                  <div class="col-12">
                    <label class="form-label small">Notes (Optional)</label>
                    <input 
                      type="text" 
                      class="form-control form-control-sm" 
                      v-model="availability[day.date].notes"
                      placeholder="e.g., Emergency cases only, Consultations only"
                    >
                  </div>
                </div>
              </div>
            </div>
  
            <div class="d-flex justify-content-end gap-2">
              <button type="button" class="btn btn-secondary" @click="loadCurrentAvailability">
                <i class="bi bi-arrow-clockwise"></i> Reset
              </button>
              <button type="submit" class="btn btn-primary" :disabled="saving">
                <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                <i v-else class="bi bi-check-circle"></i>
                {{ saving ? 'Saving...' : 'Save Availability' }}
              </button>
            </div>
          </form>
        </div>
      </div>
  
      <!-- Preview Section -->
      <div class="card border-0 shadow-sm mt-4">
        <div class="card-header bg-light">
          <h5 class="mb-0">Availability Preview</h5>
        </div>
        <div class="card-body">
          <div class="row">
            <div v-for="day in next7Days" :key="'preview-' + day.date" class="col-md-6 mb-3">
              <div 
                class="card h-100" 
                :class="availability[day.date].isAvailable ? 'border-success' : 'border-secondary'"
              >
                <div class="card-body">
                  <h6 class="card-title">
                    {{ day.label }} - {{ day.dateFormatted }}
                    <span 
                      class="badge float-end" 
                      :class="availability[day.date].isAvailable ? 'bg-success' : 'bg-secondary'"
                    >
                      {{ availability[day.date].isAvailable ? 'Available' : 'Not Available' }}
                    </span>
                  </h6>
                  <div v-if="availability[day.date].isAvailable">
                    <p class="mb-1 small">
                      <i class="bi bi-clock"></i> 
                      {{ availability[day.date].startTime }} - {{ availability[day.date].endTime }}
                    </p>
                    <p class="mb-1 small">
                      <i class="bi bi-hourglass-split"></i> 
                      {{ availability[day.date].slotDuration }} min slots
                    </p>
                    <p class="mb-1 small">
                      <i class="bi bi-people"></i> 
                      Max {{ availability[day.date].maxPatients }} patients
                    </p>
                    <p v-if="availability[day.date].notes" class="mb-0 small text-muted">
                      <i class="bi bi-info-circle"></i> {{ availability[day.date].notes }}
                    </p>
                  </div>
                  <p v-else class="mb-0 text-muted small">No availability set for this day</p>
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
  import axios from 'axios'
  import LoadingSpinner from '../../components/LoadingSpinner.vue'
  import AlertMessage from '../../components/AlertMessage.vue'
  
  export default {
    name: 'DoctorAvailability',
    components: {
      LoadingSpinner,
      AlertMessage
    },
    setup() {
      const loading = ref(true)
      const saving = ref(false)
      const alertMessage = ref(null)
      const alertType = ref('success')
      
  
     // Generate next 7 days (run once, not computed)
const next7Days = (() => {
  const days = []
  const today = new Date()
  const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
  
  for (let i = 0; i < 7; i++) {
    const date = new Date(today)
    date.setDate(today.getDate() + i)
    const dateStr = date.toISOString().split('T')[0]
    
    days.push({
      date: dateStr,
      label: i === 0 ? 'Today' : i === 1 ? 'Tomorrow' : dayNames[date.getDay()],
      dateFormatted: date.toLocaleDateString('en-US', { 
        month: 'short', 
        day: 'numeric' 
      })
    })
  }
  
  return days
})()

// Initialize availability with all dates pre-populated
const availability = ref(
  next7Days.reduce((acc, day) => {
    acc[day.date] = {
      isAvailable: false,
      startTime: '09:00',
      endTime: '17:00',
      slotDuration: 30,
      maxPatients: 10,
      notes: ''
    }
    return acc
  }, {})
)
  
     
  
      const loadCurrentAvailability = async () => {
        try {
          const response = await axios.get('/doctor/availability')
          
          if (response.data.availability) {
            // Parse the availability JSON string from backend
            const savedAvailability = typeof response.data.availability === 'string' 
              ? JSON.parse(response.data.availability) 
              : response.data.availability
  
            // Merge with default values
            Object.keys(savedAvailability).forEach(date => {
              if (availability.value[date]) {
                availability.value[date] = {
                  ...availability.value[date],
                  ...savedAvailability[date]
                }
              }
            })
          }
        } catch (error) {
          console.error('Error loading availability:', error)
          // If error, keep default values
        } finally {
          loading.value = false
        }
      }
  
      const saveAvailability = async () => {
        saving.value = true
        alertMessage.value = null
  
        try {
          // Convert to format backend expects
          const availabilityData = {}
          Object.keys(availability.value).forEach(date => {
            if (availability.value[date].isAvailable) {
              availabilityData[date] = availability.value[date]
            }
          })
  
          await axios.post('/doctor/availability', {
            availability: JSON.stringify(availabilityData)
          })
  
          alertType.value = 'success'
          alertMessage.value = 'Availability saved successfully!'
        } catch (error) {
          alertType.value = 'danger'
          alertMessage.value = error.response?.data?.message || 'Failed to save availability'
        } finally {
          saving.value = false
        }
      }
  
      onMounted(() => {
        loadCurrentAvailability()
      })
  
      return {
        loading,
        saving,
        alertMessage,
        alertType,
        availability,
        next7Days,
        loadCurrentAvailability,
        saveAvailability
      }
    }
  }
  </script>
  
  <style scoped>
  .card {
    transition: all 0.2s;
  }
  
  .card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  }
  </style>