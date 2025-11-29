<template>
  <div class="container my-5">
    <div class="d-flex align-items-center mb-4">
      <h2 class="fw-bold mb-0">
        <i class="bi bi-building me-2 text-primary"></i>
        {{ lot?.name || "Loading..." }}
      </h2>
      <button class="btn btn-outline-secondary ms-auto" @click="$router.back()">
        <i class="bi bi-arrow-left"></i> Back
      </button>
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-else-if="error" class="alert alert-danger text-center">
      {{ error }}
    </div>

    <div v-else class="row gy-3">
      <div
        v-if="spots.length === 0"
        class="col-12 text-center text-muted fs-5 py-5"
      >
        No spots found.
      </div>

      <div
        v-for="spot in spots"
        :key="spot.id"
        class="col-xxl-2 col-xl-3 col-lg-3 col-md-4 col-sm-6"
      >
        <div 
          class="card h-100 shadow-sm spot-card text-center"
          :class="spot.status === 'A' ? 'available-spot' : 'occupied-spot'"
        >
          <div class="card-body p-3">
            <div class="spot-icon mb-2">
              <i class="bi bi-car-front-fill fs-1"></i>
            </div>
            
            <h5 class="fw-bold mb-2">{{ spot.spot_number }}</h5>
            
            <p class="small fw-semibold mb-0">
              {{ spot.status === "A" ? "Available" : "Occupied" }}
            </p>

            <div v-if="spot.status === 'O' && spot.active_reservation" class="occupied-details mt-2 pt-2 border-top">
              <div class="small text-start">
                <div class="mb-1 text-truncate">
                  <i class="bi bi-person-fill me-1"></i>
                  <span>{{ spot.active_reservation.user_name || "Unknown" }}</span>
                </div>
                <div class="text-truncate">
                  <i class="bi bi-123 me-1"></i>
                  <span>{{ spot.active_reservation.vehicle_number || "N/A" }}</span>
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
import api from "@/utils/api";

export default {
  name: "ViewSpots",
  data() {
    return {
      lot: null,
      spots: [],
      loading: false,
      error: "",
      lotId: null,
    };
  },

  created() {
    this.lotId = this.$route.params.id;
    this.loadData();
  },

  methods: {
    loadData() {
      this.loading = true;

      Promise.all([
        api.get(`/lots/${this.lotId}`),
        api.get(`/lots/${this.lotId}/spots`),
      ])
        .then(([lotRes, spotsRes]) => {
          this.lot = lotRes.data || lotRes;
          this.spots = spotsRes.data || spotsRes;
        })
        .catch(() => {
          this.error = "Failed to load lot or spot data.";
        })
        .finally(() => {
          this.loading = false;
        });
    },
  },
};
</script>

<style scoped>
.spot-card {
  border-radius: 0.75rem;
  transition: all 0.3s ease;
  border-width: 2px;
}

.spot-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
}

/* Available spots - green gradient */
.available-spot {
  background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
  border-color: #28a745;
}

.available-spot .spot-icon {
  color: #28a745;
}

.available-spot h5,
.available-spot p {
  color: #155724;
}

/* Occupied spots - red gradient */
.occupied-spot {
  background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
  border-color: #dc3545;
}

.occupied-spot .spot-icon {
  color: #dc3545;
}

.occupied-spot h5,
.occupied-spot p {
  color: #721c24;
}

.occupied-details {
  border-top-color: rgba(0, 0, 0, 0.1) !important;
}

.occupied-details i {
  color: #6c757d;
}
</style>
