<template>
  <div class="login-wrapper">
    <div class="container h-100 d-flex align-items-center justify-content-center">
      <div class="card login-card shadow-lg border-0">

        <!-- Header -->
        <div class="card-header bg-primary text-white text-center py-4">
          <h3 class="mb-1">
            <i class="bi bi-hospital"></i> Hospital Management System
          </h3>
          <p class="mb-0 small">Login to your account</p>
        </div>

        <!-- Body -->
        <div class="card-body p-4 p-md-5">

          <AlertMessage
            v-if="error"
            type="danger"
            :message="error"
            @close="error = null"
          />

          <form @submit.prevent="handleLogin">
            <!-- Username -->
            <div class="mb-3">
              <label class="form-label">Username</label>
              <div class="input-group">
                <span class="input-group-text">
                  <i class="bi bi-person"></i>
                </span>
                <input 
                  type="text" 
                  class="form-control" 
                  v-model="credentials.username" 
                  required
                  placeholder="Enter username"
                />
              </div>
            </div>

            <!-- Password -->
            <div class="mb-4">
              <label class="form-label">Password</label>
              <div class="input-group">
                <span class="input-group-text">
                  <i class="bi bi-lock"></i>
                </span>
                <input 
                  type="password" 
                  class="form-control" 
                  v-model="credentials.password" 
                  required
                  placeholder="Enter password"
                />
              </div>
            </div>

            <!-- Login Button -->
            <button 
              type="submit" 
              class="btn btn-primary w-100 mb-3"
              :disabled="loading"
            >
              <span 
                v-if="loading" 
                class="spinner-border spinner-border-sm me-2"
              ></span>

              <i v-else class="bi bi-box-arrow-in-right"></i>
              {{ loading ? 'Logging in...' : 'Login' }}
            </button>
          </form>

          <!-- Register Link -->
          <div class="text-center mt-3">
            <p class="text-muted small mb-2">Don't have an account?</p>
            <router-link to="/register" class="btn btn-outline-primary btn-sm">
              <i class="bi bi-person-plus"></i> Register as Patient
            </router-link>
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
  name: 'Login',
  components: {
    AlertMessage
  },
  setup() {
    const store = useStore()
    const router = useRouter()

    const credentials = ref({
      username: '',
      password: ''
    })

    const loading = ref(false)
    const error = ref(null)

    const handleLogin = async () => {
      loading.value = true
      error.value = null

      try {
        const response = await store.dispatch('login', credentials.value)

        // Redirect based on role
        if (response.user.role === 'admin') {
          router.push('/admin/dashboard')
        } else if (response.user.role === 'doctor') {
          router.push('/doctor/dashboard')
        } else if (response.user.role === 'patient') {
          router.push('/patient/dashboard')
        }
      } catch (err) {
        error.value = err
      } finally {
        loading.value = false
      }
    }

    return {
      credentials,
      loading,
      error,
      handleLogin
    }
  }
}
</script>

<style scoped>
.login-wrapper {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
}

.login-card {
  width: 100%;
  max-width: 420px;
  animation: fadeInUp 0.5s ease;
  border-radius: 12px;
  overflow: hidden;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
