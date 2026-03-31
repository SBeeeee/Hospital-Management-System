<template>
    <div class="container mt-4">
      <div class="d-flex align-items-center mb-4">
        <button class="btn btn-outline-primary me-3" @click="$router.back()">
          <i class="bi bi-arrow-left"></i> Back
        </button>
        <h2 class="mb-0">
          <i class="bi bi-person-lines-fill"></i> Patient History
        </h2>
      </div>
  
      <LoadingSpinner v-if="loading" />
  
      <div v-else>
        <div class="card border-0 shadow-sm mb-4">
          <div class="card-header bg-primary text-white">
            <h5 class="mb-0">Treatment History</h5>
          </div>
          <div class="card-body">
            <div v-if="history.length === 0" class="text-center text-muted py-4">
              No treatment history available
            </div>
            <div v-else>
              <div 
                v-for="record in history" 
                :key="record.id" 
                class="border-bottom pb-3 mb-3"
              >
                <div class="d-flex justify-content-between align-items-start">
                  <div>
                    <h6 class="text-primary">{{ formatDate(record.date) }}</h6>
                    <p class="mb-2">
                      <strong>Diagnosis:</strong> {{ record.diagnosis }}
                    </p>
                    <p class="mb-2">
                      <strong>Prescription:</strong> {{ record.prescription }}
                    </p>
                    <p class="mb-0 text-muted" v-if="record.notes">
                      <strong>Notes:</strong> {{ record.notes }}
                    </p>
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
  import { ref, onMounted } from 'vue'
  import { useRoute } from 'vue-router'
  import axios from 'axios'
  import LoadingSpinner from '../../components/LoadingSpinner.vue'
  
  export default {
    name: 'PatientHistory',
    components: {
      LoadingSpinner
    },
    setup() {
      const route = useRoute()
      const loading = ref(true)
      const history = ref([])
  
      const fetchHistory = async () => {
        try {
          const response = await axios.get(`/doctor/patients/${route.params.id}/history`)
          history.value = response.data
        } catch (error) {
          console.error('Error fetching patient history:', error)
        } finally {
          loading.value = false
        }
      }
  
      const formatDate = (dateString) => {
        const date = new Date(dateString)
        return date.toLocaleDateString('en-US', { 
          year: 'numeric', 
          month: 'long', 
          day: 'numeric' 
        })
      }
  
      onMounted(() => {
        fetchHistory()
      })
  
      return {
        loading,
        history,
        formatDate
      }
    }
  }
  </script>