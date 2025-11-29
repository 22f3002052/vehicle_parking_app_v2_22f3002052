<template>
  <div class="container my-5">
    <div class="text-center mb-5">
      <h2 class="fw-bold">Available Parking Lots</h2>
      <p class="text-muted">Choose a parking lot and book your spot.</p>
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-if="error" class="alert alert-danger text-center">
      {{ error }}
    </div>

    <div
      v-if="!loading && lots.length === 0"
      class="text-center text-muted py-5"
    >
      No parking lots found.
    </div>

    <div class="row gy-4">
      <div v-for="lot in lots" :key="lot.id" class="col-lg-4 col-md-6">
        <div class="card h-100 parking-lot-card">
          <div
            class="icon-box d-flex align-items-center justify-content-center"
          >
            <i class="bi bi-car-front-fill fs-1 text-primary"></i>
          </div>

          <div class="card-body d-flex flex-column">
            <h5 class="card-title fw-bold">{{ lot.name }}</h5>

            <p class="text-muted small">
              <i class="bi bi-geo-alt-fill me-1"></i>
              {{ lot.address || "Unknown location" }}
            </p>

            <div class="d-flex justify-content-between align-items-center mb-3">
              <span class="fw-bold fs-5 text-primary"
                >₹{{ lot.price_per_hour }}/hr</span
              >

              <span
                :class="
                  lot.available_spots > 0 ? 'text-success' : 'text-danger'
                "
                class="fw-semibold"
              >
                {{
                  lot.available_spots > 0
                    ? lot.available_spots + " spots available"
                    : "Full"
                }}
              </span>
            </div>

            <button
              class="btn btn-primary w-100 mt-auto"
              :disabled="lot.available_spots === 0"
              @click="bookLot(lot.id)"
            >
              Book Now
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "@/utils/api";

export default {
  name: "UserDashboard",

  data() {
    return {
      lots: [],
      loading: false,
      error: "",
      defaultImg: "/images/parking-default.jpg",
    };
  },

  created() {
    this.fetchLots();
  },

  methods: {
    async fetchLots() {
      this.loading = true;
      this.error = "";

      try {
        const res = await api.get("/lots");
        this.lots = res.data || res || [];

        this.lots = this.lots.map((l) => ({
          id: l.id,
          name: l.name || "Parking Lot",
          price_per_hour: l.price_per_hour || 0,
          available_spots: l.available_spots ?? l.max_spots ?? 0,
          location: l.location || "Not specified",
          image_url: l.image_url || null,
          ...l,
        }));
      } catch (err) {
        this.error = err?.response?.data?.message || "Failed to load lots";
      } finally {
        this.loading = false;
      }
    },
    async bookLot(id) {
      try {
        // We redirect to the booking page instead of direct API call
        // The user's code had a direct call but then redirected to /user/my-booking
        // But we have a BookingPage at /user/book/:id
        // I should probably redirect to the booking page first to let them enter details
        // The user's provided code does: await api.post("/reservation/quick-book", { lot_id: id });
        // But quick-book requires vehicle number which isn't in this UI.
        // So I should redirect to the booking page.
        
        this.$router.push(`/user/book/${id}`);
      } catch (err) {
        console.error(err);
        alert(err?.response?.data?.message || "Booking failed");
      }
    },
  },
};
</script>

<style scoped>
.parking-lot-card {
  border: 1px solid #e9ecef;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border-radius: 0.75rem;
  transition: 0.3s ease;
}
.parking-lot-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}
.card-img-top {
  height: 200px;
  object-fit: cover;
}
.icon-box {
  height: 180px;
  background: #f8f9fa;
  border-bottom: 1px solid #e5e5e5;
}
</style>
