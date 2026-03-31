<template>
    <div class="container mt-4">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2><i class="bi bi-person-badge"></i> Doctor Management</h2>
        <button class="btn btn-primary" @click="showAddModal = true">
          <i class="bi bi-plus-circle"></i> Add Doctor
        </button>
      </div>
  
      <AlertMessage 
        v-if="alertMessage" 
        :type="alertType" 
        :message="alertMessage" 
        @close="alertMessage = null" 
      />
  
      <LoadingSpinner v-if="loading" />
  
      <div v-else class="card border-0 shadow-sm">
        <div class="card-body">
          <div class="table-responsive">
            <table class="table table-hover">
              <thead class="table-light">
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Specialization</th>
                  <th>Phone</th>
                  <th>Email</th>
                  <th>Experience</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="doctor in doctors" :key="doctor.id">
                  <td>{{ doctor.id }}</td>
                  <td>{{ doctor.name }}</td>
                  <td>
                    <span class="badge bg-info">{{ doctor.specialization }}</span>
                  </td>
                  <td>{{ doctor.phone }}</td>
                  <td>{{ doctor.email }}</td>
                  <td>{{ doctor.experience }} years</td>
                  <td>
                    <button class="btn btn-sm btn-warning me-2" @click="editDoctor(doctor)">
                      <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-danger" @click="confirmDelete(doctor)">
                      <i class="bi bi-trash"></i>
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
  
      <!-- Add/Edit Doctor Modal -->
      <div class="modal" :class="{ show: showAddModal }" :style="{ display: showAddModal ? 'block' : 'none' }" tabindex="-1">
        <div class="modal-dialog modal-lg">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">
                {{ editMode ? 'Edit Doctor' : 'Add New Doctor' }}
              </h5>
              <button type="button" class="btn-close" @click="closeModal"></button>
            </div>
            <form @submit.prevent="saveDoctor">
              <div class="modal-body">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Name *</label>
                    <input type="text" class="form-control" v-model="doctorForm.name" required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Specialization *</label>
                    <input type="text" class="form-control" v-model="doctorForm.specialization" required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Phone *</label>
                    <input type="tel" class="form-control" v-model="doctorForm.phone" required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Email *</label>
                    <input type="email" class="form-control" v-model="doctorForm.email" required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Experience (years)</label>
                    <input type="number" class="form-control" v-model="doctorForm.experience" min="0">
                  </div>
                  <div class="col-md-6 mb-3" v-if="!editMode">
                    <label class="form-label">Username *</label>
                    <input type="text" class="form-control" v-model="doctorForm.username" required>
                  </div>
                  <div class="col-md-6 mb-3" v-if="!editMode">
                    <label class="form-label">Password *</label>
                    <input type="password" class="form-control" v-model="doctorForm.password" required minlength="6">
                  </div>
                </div>
              </div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" @click="closeModal">Cancel</button>
                <button type="submit" class="btn btn-primary" :disabled="saving">
                  <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                  {{ saving ? 'Saving...' : 'Save' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
      <div class="modal-backdrop" :class="{ show: showAddModal }" v-if="showAddModal"></div>
    </div>
  </template>
  
  <script>
  import { ref, onMounted } from 'vue'
  import axios from 'axios'
  import AlertMessage from '../../components/AlertMessage.vue'
  import LoadingSpinner from '../../components/LoadingSpinner.vue'
  
  export default {
    name: 'DoctorManagement',
    components: {
      AlertMessage,
      LoadingSpinner
    },
    setup() {
      const loading = ref(true)
      const saving = ref(false)
      const doctors = ref([])
      const showAddModal = ref(false)
      const editMode = ref(false)
      const alertMessage = ref(null)
      const alertType = ref('success')
  
      const doctorForm = ref({
        id: null,
        name: '',
        specialization: '',
        phone: '',
        email: '',
        experience: 0,
        username: '',
        password: ''
      })
  
      const fetchDoctors = async () => {
        try {
          const response = await axios.get('/admin/doctors')
          doctors.value = response.data
        } catch (error) {
          alertType.value = 'danger'
          alertMessage.value = 'Failed to fetch doctors'
        } finally {
          loading.value = false
        }
      }
  
      const editDoctor = (doctor) => {
        editMode.value = true
        doctorForm.value = { ...doctor }
        showAddModal.value = true
      }
  
      const saveDoctor = async () => {
        saving.value = true
        try {
          if (editMode.value) {
            await axios.put(`/admin/doctors/${doctorForm.value.id}`, doctorForm.value)
            alertMessage.value = 'Doctor updated successfully'
          } else {
            await axios.post('/admin/doctors', doctorForm.value)
            alertMessage.value = 'Doctor added successfully'
          }
          alertType.value = 'success'
          closeModal()
          fetchDoctors()
        } catch (error) {
          alertType.value = 'danger'
          alertMessage.value = error.response?.data?.message || 'Operation failed'
        } finally {
          saving.value = false
        }
      }
  
      const confirmDelete = async (doctor) => {
        if (confirm(`Are you sure you want to delete ${doctor.name}?`)) {
          try {
            await axios.delete(`/admin/doctors/${doctor.id}`)
            alertType.value = 'success'
            alertMessage.value = 'Doctor deleted successfully'
            fetchDoctors()
          } catch (error) {
            alertType.value = 'danger'
            alertMessage.value = 'Failed to delete doctor'
          }
        }
      }
  
      const closeModal = () => {
        showAddModal.value = false
        editMode.value = false
        doctorForm.value = {
          id: null,
          name: '',
          specialization: '',
          phone: '',
          email: '',
          experience: 0,
          username: '',
          password: ''
        }
      }
  
      onMounted(() => {
        fetchDoctors()
      })
  
      return {
        loading,
        saving,
        doctors,
        showAddModal,
        editMode,
        alertMessage,
        alertType,
        doctorForm,
        editDoctor,
        saveDoctor,
        confirmDelete,
        closeModal
      }
    }
  }
  </script>
  
  <style scoped>
  .modal.show {
    display: block;
    background-color: rgba(0, 0, 0, 0.5);
  }
  
  .modal-backdrop.show {
    opacity: 0.5;
  }
  </style>