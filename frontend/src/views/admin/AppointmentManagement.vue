<template>
    <div class="container mt-4">
      <h2 class="mb-4">
        <i class="bi bi-calendar-check"></i> Appointment Management
      </h2>
  
      <LoadingSpinner v-if="loading" />
  
      <div v-else class="card border-0 shadow-sm">
        <div class="card-body">
          <div class="table-responsive">
            <table class="table table-hover">
              <thead class="table-light">
                <tr>
                  <th>ID</th>
                  <th>Patient</th>
                  <th>Doctor</th>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Reason</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="appointment in appointments" :key="appointment.id">
                  <td>{{ appointment.id }}</td>
                  <td>{{ appointment.patient_name }}</td>
                  <td>{{ appointment.doctor_name }}</td>
                  <td>{{ formatDate(appointment.date) }}</td>
                  <td>{{ appointment.time }}</td>
                  <td>{{ appointment.reason }}</td>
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
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script>
  import { ref, onMounted } from 'vue'
  import axios from 'axios'
  import LoadingSpinner from '../../components/LoadingSpinner.vue'
  
  export default {
    name: 'AppointmentManagement',
    components: {
      LoadingSpinner
    },
    setup() {
      const loading = ref(true)
      const appointments = ref([])
  
      const fetchAppointments = async () => {
        try {
          const response = await axios.get('/admin/appointments')
          appointments.value = response.data
        } catch (error) {
          console.error('Error fetching appointments:', error)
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
  
      onMounted(() => {
        fetchAppointments()
      })
  
      return {
        loading,
        appointments,
        formatDate
      }
    }
  }
  </script>