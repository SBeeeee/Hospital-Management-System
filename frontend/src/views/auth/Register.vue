<template>
    <div class="register-container">
      <div class="row justify-content-center">
        <div class="col-md-6">
          <div class="card shadow-lg border-0 rounded-lg mt-5">
            <div class="card-header bg-primary text-white text-center py-4">
              <h3 class="mb-0">
                <i class="bi bi-person-plus"></i> Patient Registration
              </h3>
            </div>
            <div class="card-body p-4">
              <AlertMessage 
                v-if="success" 
                type="success" 
                :message="success" 
                @close="success = null" 
              />
              <AlertMessage 
                v-if="error" 
                type="danger" 
                :message="error" 
                @close="error = null" 
              />
  
              <form @submit.prevent="handleRegister">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Full Name *</label>
                    <input 
                      type="text" 
                      class="form-control" 
                      v-model="formData.name" 
                      required
                    >
                  </div>
  
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Username *</label>
                    <input 
                      type="text" 
                      class="form-control" 
                      v-model="formData.username" 
                      required
                    >
                  </div>
  
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Email *</label>
                    <input 
                      type="email" 
                      class="form-control" 
                      v-model="formData.email" 
                      required
                    >
                  </div>
  
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Phone *</label>
                    <input 
                      type="tel" 
                      class="form-control" 
                      v-model="formData.phone" 
                      required
                      pattern="[0-9]{10}"
                    >
                  </div>
  
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Password *</label>
                    <input 
                      type="password" 
                      class="form-control" 
                      v-model="formData.password" 
                      required
                      minlength="6"
                    >
                  </div>
  
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Date of Birth</label>
                    <input 
                      type="date" 
                      class="form-control" 
                      v-model="formData.date_of_birth"
                    >
                  </div>
  
                  <div class="col-12 mb-3">
                    <label class="form-label">Address</label>
                    <textarea 
                      class="form-control" 
                      v-model="formData.address" 
                      rows="2"
                    ></textarea>
                  </div>
                </div>
  
                <button type="submit" class="btn btn-primary w-100" :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ loading ? 'Registering...' : 'Register' }}
                </button>
              </form>
  
              <hr class="my-4">
  
              <div class="text-center">
                <p class="text-muted">Already have an account?</p>
                <router-link to="/login" class="btn btn-outline-primary">
                  <i class="bi bi-box-arrow-in-right"></i> Login
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script>
  import { ref } from 'vue'
  import { useStore } from 'vuex'
  import { useRouter } from 'vue-router'
  import AlertMessage from '../../components/AlertMessage.vue'
  
  export default {
    name: 'Register',
    components: {
      AlertMessage
    },
    setup() {
      const store = useStore()
      const router = useRouter()
  
      const formData = ref({
        name: '',
        username: '',
        email: '',
        phone: '',
        password: '',
        date_of_birth: '',
        address: ''
      })
  
      const loading = ref(false)
      const error = ref(null)
      const success = ref(null)
  
      const handleRegister = async () => {
        loading.value = true
        error.value = null
        success.value = null
  
        try {
          await store.dispatch('register', formData.value)
          success.value = 'Registration successful! Redirecting to login...'
          
          setTimeout(() => {
            router.push('/login')
          }, 2000)
        } catch (err) {
          error.value = err
        } finally {
          loading.value = false
        }
      }
  
      return {
        formData,
        loading,
        error,
        success,
        handleRegister
      }
    }
  }
  </script>
  
  <style scoped>
  .register-container {
    min-height: 100vh;
    display: flex;
    align-items: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 20px 0;
  }
  </style>