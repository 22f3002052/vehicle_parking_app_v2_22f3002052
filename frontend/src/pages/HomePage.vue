<template>
  <div>
    <div class="hero-section text-white py-5">
      <div class="container">
        <div class="row align-items-center">
          <div class="col-lg-6">
            <h1 class="display-4 fw-bold mb-3">Smart Parking Made Simple</h1>
            <p class="lead mb-4">
              Book parking spots, manage your vehicles, and access city-wide
              parking lots instantly.
            </p>
            <button @click="goToDashboard" class="btn btn-light btn-lg">
              View Parking Lots
            </button>
          </div>
          <div class="col-lg-6 d-none d-lg-block text-center">
            <i class="bi bi-p-square-fill hero-icon"></i>
          </div>
        </div>
      </div>
    </div>

    <div class="container py-5">
      <div class="row g-4">
        <div class="col-md-4">
          <div class="card h-100 border-0 shadow-sm feature-card">
            <div class="card-body text-center p-4">
              <div class="display-5 mb-3 text-primary">
                <i class="bi bi-geo-alt-fill"></i>
              </div>
              <h5 class="card-title">Nearby Lots</h5>
              <p class="text-muted">
                Find and explore parking lots around you with real-time
                availability.
              </p>
            </div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="card h-100 border-0 shadow-sm feature-card">
            <div class="card-body text-center p-4">
              <div class="display-5 mb-3 text-primary">
                <i class="bi bi-car-front-fill"></i>
              </div>
              <h5 class="card-title">Spot Booking</h5>
              <p class="text-muted">
                Reserve parking spots instantly and avoid unnecessary delays.
              </p>
            </div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="card h-100 border-0 shadow-sm feature-card">
            <div class="card-body text-center p-4">
              <div class="display-5 mb-3 text-primary">
                <i class="bi bi-shield-lock-fill"></i>
              </div>
              <h5 class="card-title">Secure Access</h5>
              <p class="text-muted">
                All bookings and user data are protected with secure
                authentication.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="bg-light py-5">
      <div class="container">
        <h2 class="text-center mb-4">Parking Categories</h2>
        <div class="row g-4">
          <div
            v-for="category in categories"
            :key="category.name"
            class="col-6 col-md-3"
          >
            <router-link
              :to="{ path: '/lots', query: { type: category.name } }"
              class="text-decoration-none"
            >
              <div class="card h-100 border-0 shadow-sm hover-lift">
                <div class="card-body text-center p-4">
                  <i
                    :class="category.icon + ' display-6 mb-3 text-primary'"
                  ></i>
                  <h6 class="text-dark">{{ category.name }}</h6>
                </div>
              </div>
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useUserStore } from "@/stores/user";

export default {
  name: "HomePage",
  setup() {
    const userStore = useUserStore();
    const goToDashboard = () => {
      const role = userStore.user?.role || localStorage.getItem("userRole");
      if (role === "admin") window.location.href = "/admin/dashboard";
      else window.location.href = "/user/dashboard";
    };
    return { goToDashboard };
  },
  data() {
    return {
      categories: [
        { name: "Open Parking", icon: "bi bi-square" },
        { name: "Covered Parking", icon: "bi bi-house-door-fill" },
        { name: "Two-Wheeler", icon: "bi bi-bicycle" },
        { name: "Four-Wheeler", icon: "bi bi-car-front-fill" },
        { name: "EV Charging", icon: "bi bi-lightning-charge-fill" },
        { name: "Premium", icon: "bi bi-stars" },
        { name: "Accessible", icon: "bi bi-person-wheelchair" },
        { name: "Reserved", icon: "bi bi-lock-fill" },
      ],
    };
  },
};
</script>

<style scoped>
.hero-section {
  background: linear-gradient(135deg, #0d6efd, #0b78d1);
}
.hero-icon {
  font-size: 180px;
  opacity: 0.9;
  text-shadow: 2px 2px 8px rgba(0, 0, 0, 0.15);
}
.hover-lift {
  transition: transform 0.2s ease;
}
.hover-lift:hover {
  transform: translateY(-5px);
}
.feature-card {
  transition: 0.2s ease;
}
.feature-card:hover {
  transform: translateY(-5px);
}
</style>
