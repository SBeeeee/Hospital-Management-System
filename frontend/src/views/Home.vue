<template>
    <div class="home-page">
      <!-- Navigation Bar -->
      <nav class="navbar navbar-expand-lg navbar-light bg-white shadow-sm sticky-top">
        <div class="container">
          <a class="navbar-brand d-flex align-items-center" href="#">
            <i class="bi bi-hospital fs-3 text-primary me-2"></i>
            <span class="fw-bold">Hospital Management</span>
          </a>
          <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
            <span class="navbar-toggler-icon"></span>
          </button>
          <div class="collapse navbar-collapse" id="navbarNav">
            <ul class="navbar-nav ms-auto">
              <li class="nav-item">
                <router-link to="/login" class="nav-link">
                  <i class="bi bi-box-arrow-in-right"></i> Login
                </router-link>
              </li>
              <li class="nav-item">
                <router-link to="/register" class="btn btn-primary ms-2">
                  <i class="bi bi-person-plus"></i> Register
                </router-link>
              </li>
            </ul>
          </div>
        </div>
      </nav>
  
      <!-- Hero Section -->
      <section class="hero-section py-5" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
        <div class="container py-5">
          <div class="row align-items-center">
            <div class="col-lg-6 mb-4 mb-lg-0">
              <h1 class="display-3 fw-bold mb-4">Welcome to Hospital Management System</h1>
              <p class="lead mb-4">
                Modern healthcare management for patients, doctors, and administrators. 
                Book appointments, manage schedules, and track medical records all in one place.
              </p>
              <div class="d-flex gap-3 flex-wrap">
                <router-link to="/register" class="btn btn-light btn-lg px-4">
                  <i class="bi bi-rocket-takeoff"></i> Get Started
                </router-link>
                <router-link to="/login" class="btn btn-outline-light btn-lg px-4">
                  <i class="bi bi-box-arrow-in-right"></i> Sign In
                </router-link>
              </div>
            </div>
            <div class="col-lg-6 text-center">
              <i class="bi bi-hospital display-1" style="font-size: 15rem; opacity: 0.2;"></i>
            </div>
          </div>
        </div>
      </section>
  
      <!-- Features Section -->
      <section class="py-5 bg-light">
        <div class="container py-5">
          <div class="text-center mb-5">
            <h2 class="display-5 fw-bold">Features for Everyone</h2>
            <p class="lead text-muted">Comprehensive tools for all healthcare stakeholders</p>
          </div>
  
          <div class="row g-4">
            <!-- Patient Features -->
            <div class="col-md-4">
              <div class="card h-100 border-0 shadow-sm hover-card">
                <div class="card-body text-center p-4">
                  <div class="feature-icon bg-primary bg-opacity-10 rounded-circle mx-auto mb-4" 
                       style="width: 80px; height: 80px; display: flex; align-items: center; justify-content: center;">
                    <i class="bi bi-person-heart fs-1 text-primary"></i>
                  </div>
                  <h4 class="card-title fw-bold mb-3">For Patients</h4>
                  <p class="card-text text-muted mb-4">
                    Book appointments with doctors, view your medical history, and manage your health records easily.
                  </p>
                  <ul class="list-unstyled text-start">
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Online appointment booking
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      View treatment history
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Export medical records
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Daily email reminders
                    </li>
                  </ul>
                </div>
              </div>
            </div>
  
            <!-- Doctor Features -->
            <div class="col-md-4">
              <div class="card h-100 border-0 shadow-sm hover-card">
                <div class="card-body text-center p-4">
                  <div class="feature-icon bg-success bg-opacity-10 rounded-circle mx-auto mb-4" 
                       style="width: 80px; height: 80px; display: flex; align-items: center; justify-content: center;">
                    <i class="bi bi-clipboard2-pulse fs-1 text-success"></i>
                  </div>
                  <h4 class="card-title fw-bold mb-3">For Doctors</h4>
                  <p class="card-text text-muted mb-4">
                    Manage your schedule, view patient history, and maintain digital treatment records efficiently.
                  </p>
                  <ul class="list-unstyled text-start">
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Manage availability
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      View patient records
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Complete appointments
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Monthly activity reports
                    </li>
                  </ul>
                </div>
              </div>
            </div>
  
            <!-- Admin Features -->
            <div class="col-md-4">
              <div class="card h-100 border-0 shadow-sm hover-card">
                <div class="card-body text-center p-4">
                  <div class="feature-icon bg-warning bg-opacity-10 rounded-circle mx-auto mb-4" 
                       style="width: 80px; height: 80px; display: flex; align-items: center; justify-content: center;">
                    <i class="bi bi-gear-fill fs-1 text-warning"></i>
                  </div>
                  <h4 class="card-title fw-bold mb-3">For Administrators</h4>
                  <p class="card-text text-muted mb-4">
                    Complete control over hospital operations, manage doctors, patients, and appointments.
                  </p>
                  <ul class="list-unstyled text-start">
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Manage doctors & staff
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      View all appointments
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Search & analytics
                    </li>
                    <li class="mb-2">
                      <i class="bi bi-check-circle-fill text-success me-2"></i>
                      Full system control
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
  
      <!-- Stats Section -->
      <section class="py-5" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
        <div class="container py-4">
          <div class="row text-center g-4">
            <div class="col-md-4">
              <div class="stat-item">
                <div class="display-3 fw-bold mb-2">24/7</div>
                <p class="lead mb-0">Available Support</p>
              </div>
            </div>
            <div class="col-md-4">
              <div class="stat-item">
                <div class="display-3 fw-bold mb-2">100%</div>
                <p class="lead mb-0">Secure & Private</p>
              </div>
            </div>
            <div class="col-md-4">
              <div class="stat-item">
                <div class="display-3 fw-bold mb-2">
                  <i class="bi bi-lightning-charge-fill"></i>
                </div>
                <p class="lead mb-0">Fast Booking</p>
              </div>
            </div>
          </div>
        </div>
      </section>
  
      <!-- How It Works -->
      <section class="py-5">
        <div class="container py-5">
          <div class="text-center mb-5">
            <h2 class="display-5 fw-bold">How It Works</h2>
            <p class="lead text-muted">Get started in just 3 simple steps</p>
          </div>
  
          <div class="row g-4">
            <div class="col-md-4">
              <div class="text-center">
                <div class="step-number bg-primary text-white rounded-circle mx-auto mb-3" 
                     style="width: 60px; height: 60px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; font-weight: bold;">
                  1
                </div>
                <h5 class="fw-bold mb-3">Create Account</h5>
                <p class="text-muted">Sign up as a patient in just a few clicks. It's free and takes less than a minute.</p>
              </div>
            </div>
            <div class="col-md-4">
              <div class="text-center">
                <div class="step-number bg-primary text-white rounded-circle mx-auto mb-3" 
                     style="width: 60px; height: 60px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; font-weight: bold;">
                  2
                </div>
                <h5 class="fw-bold mb-3">Find Your Doctor</h5>
                <p class="text-muted">Search for doctors by specialization and check their availability in real-time.</p>
              </div>
            </div>
            <div class="col-md-4">
              <div class="text-center">
                <div class="step-number bg-primary text-white rounded-circle mx-auto mb-3" 
                     style="width: 60px; height: 60px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; font-weight: bold;">
                  3
                </div>
                <h5 class="fw-bold mb-3">Book Appointment</h5>
                <p class="text-muted">Choose a convenient time slot and receive instant confirmation via email.</p>
              </div>
            </div>
          </div>
        </div>
      </section>
  
      <!-- CTA Section -->
      <section class="py-5 bg-light">
        <div class="container py-5 text-center">
          <h2 class="display-5 fw-bold mb-4">Ready to Get Started?</h2>
          <p class="lead text-muted mb-4">Join thousands of users managing their healthcare efficiently.</p>
          <router-link to="/register" class="btn btn-primary btn-lg px-5">
            <i class="bi bi-person-plus"></i> Create Your Account
          </router-link>
        </div>
      </section>
  
      <!-- Footer -->
      <footer class="bg-dark text-white py-5">
        <div class="container">
          <div class="row g-4">
            <div class="col-md-4">
              <h5 class="fw-bold mb-3">
                <i class="bi bi-hospital me-2"></i>Hospital Management
              </h5>
              <p class="text-white-50">Modern healthcare management system for the digital age.</p>
            </div>
            <div class="col-md-4">
              <h5 class="fw-bold mb-3">Quick Links</h5>
              <ul class="list-unstyled">
                <li class="mb-2">
                  <router-link to="/login" class="text-white-50 text-decoration-none">
                    <i class="bi bi-chevron-right"></i> Login
                  </router-link>
                </li>
                <li class="mb-2">
                  <router-link to="/register" class="text-white-50 text-decoration-none">
                    <i class="bi bi-chevron-right"></i> Register
                  </router-link>
                </li>
              </ul>
            </div>
            <div class="col-md-4">
              <h5 class="fw-bold mb-3">Contact</h5>
              <p class="text-white-50 mb-2">
                <i class="bi bi-envelope me-2"></i>support@hospital.com
              </p>
              <p class="text-white-50 mb-2">
                <i class="bi bi-telephone me-2"></i>+1 234 567 890
              </p>
            </div>
          </div>
          <hr class="my-4 border-secondary">
          <div class="text-center text-white-50">
            <p class="mb-0">&copy; 2025 Hospital Management System. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  </template>
  
  <script>
  export default {
    name: 'Home'
  }
  </script>
  
  <style scoped>
  .home-page {
    overflow-x: hidden;
  }
  
  .hover-card {
    transition: transform 0.3s ease, box-shadow 0.3s ease;
  }
  
  .hover-card:hover {
    transform: translateY(-10px);
    box-shadow: 0 1rem 3rem rgba(0, 0, 0, 0.175) !important;
  }
  
  .hero-section {
    min-height: 500px;
  }
  
  .stat-item {
    padding: 1rem;
  }
  
  /* Smooth scroll */
  html {
    scroll-behavior: smooth;
  }
  
  /* Navbar shadow on scroll */
  .navbar.shadow-sm {
    box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075) !important;
  }
  </style>