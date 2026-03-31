<template>
    <div class="container mt-4">
      <h2 class="mb-4">
        <i class="bi bi-search"></i> Search Records
      </h2>
  
      <div class="row">
        <div class="col-md-6 mb-4">
          <div class="card border-0 shadow-sm">
            <div class="card-header bg-primary text-white">
              <h5 class="mb-0"><i class="bi bi-person-badge"></i> Search Doctors</h5>
            </div>
            <div class="card-body">
              <div class="input-group mb-3">
                <input 
                  type="text" 
                  class="form-control" 
                  v-model="doctorQuery" 
                  placeholder="Search by name or specialization"
                  @keyup.enter="searchDoctors"
                >
                <button class="btn btn-primary" @click="searchDoctors">
                  <i class="bi bi-search"></i>
                </button>
              </div>
  
              <div v-if="doctorResults.length > 0" class="list-group">
                <div 
                  v-for="doctor in doctorResults" 
                  :key="doctor.id" 
                  class="list-group-item"
                >
                  <div class="d-flex justify-content-between align-items-center">
                    <div>
                      <h6 class="mb-1">{{ doctor.name }}</h6>
                      <small class="text-muted">
                        <span class="badge bg-info">{{ doctor.specialization }}</span> | 
                        {{ doctor.phone }} | {{ doctor.email }}
                      </small>
                    </div>
                  </div>
                </div>
              </div>
              <p v-else-if="doctorSearched" class="text-muted text-center mt-3">
                No doctors found
              </p>
            </div>
          </div>
        </div>
  
        <div class="col-md-6 mb-4">
          <div class="card border-0 shadow-sm">
            <div class="card-header bg-success text-white">
              <h5 class="mb-0"><i class="bi bi-people"></i> Search Patients</h5>
            </div>
            <div class="card-body">
              <div class="input-group mb-3">
                <input 
                  type="text" 
                  class="form-control" 
                  v-model="patientQuery" 
                  placeholder="Search by name or phone"
                  @keyup.enter="searchPatients"
                >
                <button class="btn btn-success" @click="searchPatients">
                  <i class="bi bi-search"></i>
                </button>
              </div>
  
              <div v-if="patientResults.length > 0" class="list-group">
                <div 
                  v-for="patient in patientResults" 
                  :key="patient.id" 
                  class="list-group-item"
                >
                  <div class="d-flex justify-content-between align-items-center">
                    <div>
                      <h6 class="mb-1">{{ patient.name }}</h6>
                      <small class="text-muted">
                        {{ patient.phone }} | {{ patient.email }}
                      </small>
                      <br>
                      <small class="text-muted">{{ patient.address }}</small>
                    </div>
                  </div>
                </div>
              </div>
              <p v-else-if="patientSearched" class="text-muted text-center mt-3">
                No patients found
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script>
  import { ref } from 'vue'
  import axios from 'axios'
  
  export default {
    name: 'SearchPage',
    setup() {
      const doctorQuery = ref('')
      const patientQuery = ref('')
      const doctorResults = ref([])
      const patientResults = ref([])
      const doctorSearched = ref(false)
      const patientSearched = ref(false)
  
      const searchDoctors = async () => {
        if (!doctorQuery.value) return
        
        try {
          const response = await axios.get(`/admin/search/doctors?q=${doctorQuery.value}`)
          doctorResults.value = response.data
          doctorSearched.value = true
        } catch (error) {
          console.error('Error searching doctors:', error)
        }
      }
  
      const searchPatients = async () => {
        if (!patientQuery.value) return
        
        try {
          const response = await axios.get(`/admin/search/patients?q=${patientQuery.value}`)
          patientResults.value = response.data
          patientSearched.value = true
        } catch (error) {
          console.error('Error searching patients:', error)
        }
      }
  
      return {
        doctorQuery,
        patientQuery,
        doctorResults,
        patientResults,
        doctorSearched,
        patientSearched,
        searchDoctors,
        searchPatients
      }
    }
  }
  </script>