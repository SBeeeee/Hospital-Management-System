<template>
    <div class="container mt-4">
      <h2 class="mb-4">
        <i class="bi bi-person-circle"></i> My Profile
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
  
              <LoadingSpinner v-if="loading" />
  
              <form v-else @submit.prevent="updateProfile">
                <div class="mb-3">
                  <label class="form-label">Full Name *</label>
                  <input 
                    type="text" 
                    class="form-control" 
                    v-model="profileForm.name" 
                    required
                  >
                </div>
  
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Email *</label>
                    <input 
                      type="email" 
                      class="form-control" 
                      v-model="profileForm.email" 
                      disabled
                    >
                    <small class="text-muted">Email cannot be changed</small>
                  </div>
  
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Phone *</label>
                    <input 
                      type="tel" 
                      class="form-control" 
                      v-model="profileForm.phone" 
                      required
                    >
                  </div>
                </div>
  
                <div class="mb-3">
                  <label class="form-label">Date of Birth</label>
                  <input 
                    type="date" 
                    class="form-control" 
                    v-model="profileForm.date_of_birth"
                  >
                </div>
  
                <div class="mb-3">
                  <label class="form-label">Address</label>
                  <textarea 
                    class="form-control" 
                    v-model="profileForm.address" 
                    rows="3"
                  ></textarea>
                </div>
  
                <button type="submit" class="btn btn-primary" :disabled="saving">
                  <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                  <i v-else class="bi bi-check-circle"></i>
                  {{ saving ? 'Updating...' : 'Update Profile' }}
                </button>
              </form>
            </div>
          </div>
        </div>
  
        <div class="col-md-4">
          <div class="card border-0 shadow-sm mb-3">
            <div class="card-body text-center">
              <div class="avatar-circle bg-primary text-white mx-auto mb-3">
                <i class="bi bi-person fs-1"></i>
              </div>
              <h5>{{ profileForm.name }}</h5>
              <p class="text-muted mb-0">{{ profileForm.email }}</p>
            </div>
          </div>
  
          <div class="card border-0 shadow-sm bg-light">
            <div class="card-body">
              <h6 class="card-title">Export Treatment History</h6>
              <p class="small text-muted">Download your complete treatment history as CSV</p>
              <button 
                class="btn btn-outline-primary btn-sm w-100" 
                @click="exportHistory"
                :disabled="exporting"
              >
                <span v-if="exporting" class="spinner-border spinner-border-sm me-2"></span>
                <i v-else class="bi bi-download"></i>
                {{ exporting ? 'Exporting...' : 'Export CSV' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script>
  import { ref, onMounted } from 'vue'
  import axios from 'axios'
  import LoadingSpinner from '../../components/LoadingSpinner.vue'
  import AlertMessage from '../../components/AlertMessage.vue'
  
  export default {
    name: 'Profile',
    components: {
      LoadingSpinner,
      AlertMessage
    },
    setup() {
      const loading = ref(true)
      const saving = ref(false)
      const exporting = ref(false)
      const alertMessage = ref(null)
      const alertType = ref('success')
  
      const profileForm = ref({
        name: '',
        email: '',
        phone: '',
        date_of_birth: '',
        address: ''
      })
  
      const fetchProfile = async () => {
        try {
          const response = await axios.get('/patient/profile')
          profileForm.value = response.data
        } catch (error) {
          console.error('Error fetching profile:', error)
        } finally {
          loading.value = false
        }
      }
  
      const updateProfile = async () => {
        saving.value = true
        alertMessage.value = null
  
        try {
          await axios.put('/patient/profile', profileForm.value)
          alertType.value = 'success'
          alertMessage.value = 'Profile updated successfully'
        } catch (error) {
          alertType.value = 'danger'
          alertMessage.value = 'Failed to update profile'
        } finally {
          saving.value = false
        }
      }
  
      const exportHistory = async () => {
        exporting.value = true
        try {
          await axios.post('/patient/export-treatments')
          alertType.value = 'success'
          alertMessage.value = 'Export started! You will receive an email with the CSV file.'
        } catch (error) {
          alertType.value = 'danger'
          alertMessage.value = 'Failed to export treatment history'
        } finally {
          exporting.value = false
        }
      }
  
      onMounted(() => {
        fetchProfile()
      })
  
      return {
        loading,
        saving,
        exporting,
        alertMessage,
        alertType,
        profileForm,
        updateProfile,
        exportHistory
      }
    }
  }
  </script>
  
  <style scoped>
  .avatar-circle {
    width: 100px;
    height: 100px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  </style>