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

    <div v-else class="row gy-4">
      <div
        v-if="spots.length === 0"
        class="col-12 text-center text-muted fs-5 py-5"
      >
        No spots found.
      </div>

      <div
        v-for="spot in spots"
        :key="spot.id"
        class="col-lg-3 col-md-4 col-sm-6"
      >
        <div class="card h-100 shadow-sm spot-card">
          <div class="card-body">
            <h5 class="fw-bold">Spot #{{ spot.spot_number }}</h5>

            <p class="text-muted small">
              <i class="bi bi-signpost-split me-1"></i>
              Status:
              <span
                :class="spot.status === 'A' ? 'text-success' : 'text-danger'"
                class="fw-semibold"
              >
                {{ spot.status === "A" ? "Available" : "Occupied" }}
              </span>
            </p>

            <div v-if="spot.active_reservation" class="occupied-box mt-3">
              <p class="small mb-1">
                <i class="bi bi-person-fill me-2"></i>
                <strong>User:</strong>
                {{ spot.active_reservation.user_name || "Unknown" }}
              </p>

              <p class="small mb-1">
                <i class="bi bi-car-front-fill me-2"></i>
                <strong>Vehicle:</strong>
                {{ spot.active_reservation.vehicle_number }}
              </p>

              <!-- <p class="small mb-1"> -->
              <!--   <i class="bi bi-clock-fill me-2"></i> -->
              <!--   <strong>Start:</strong> -->
              <!--   {{ formatDate(spot.active_reservation.parking_start) }} -->
              <!-- </p> -->

              <p class="small mb-1">
                <i class="bi bi-hash me-2"></i>
                <strong>Reservation ID:</strong>
                {{ spot.active_reservation.id }}
              </p>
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

    formatDate(date) {
      if (!date) return "N/A";
      return new Date(date).toLocaleString();
    },
  },
};
</script>

<style scoped>
.spot-card {
  border-radius: 0.75rem;
  border: 1px solid #e9ecef;
  transition: 0.2s ease;
}
.spot-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}
.occupied-box {
  background: #fff3cd;
  border: 1px solid #ffecb5;
  border-radius: 8px;
  padding: 10px;
}
</style>
