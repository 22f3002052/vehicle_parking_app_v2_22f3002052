<template>
  <div class="container py-5">
    <h2 class="mb-4">My Bookings</h2>

    <div v-if="loading" class="text-center">
      <div class="spinner-border"></div>
    </div>

    <div v-else>
      <!-- Active Booking Section -->
      <div class="mb-5">
        <h4 class="fw-bold text-primary mb-3">Active Booking</h4>
        <div v-if="!activeBooking" class="alert alert-light border">
          You have no active bookings.
        </div>
        <div v-else class="card p-4 shadow-sm border-primary">
          <div class="row align-items-center">
            <div class="col-md-8">
              <h4 class="fw-bold mb-2">{{ activeBooking.lot_name || 'Parking Lot' }}</h4>
              <p class="mb-1"><strong>Spot:</strong> {{ activeBooking.spot_number }}</p>
              <p class="mb-1"><strong>Vehicle:</strong> {{ activeBooking.vehicle_number || 'N/A' }}</p>
              <p class="mb-0"><strong>Start Time:</strong> {{ formatDate(activeBooking.parking_start) }}</p>
            </div>
            <div class="col-md-4 text-end mt-3 mt-md-0">
              <button class="btn btn-danger" @click="releaseSpot(activeBooking.id)">
                Release Spot
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Booking History Section -->
      <div>
        <h4 class="fw-bold text-secondary mb-3">Booking History</h4>
        <div v-if="pastBookings.length === 0" class="text-muted">
          No past bookings found.
        </div>
        <div v-else class="table-responsive">
          <table class="table table-hover">
            <thead class="table-light">
              <tr>
                <th>Lot</th>
                <th>Spot</th>
                <th>Start Time</th>
                <th>End Time</th>
                <th>Duration</th>
                <th>Cost</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="booking in pastBookings" :key="booking.id">
                <td>{{ booking.lot_name || 'N/A' }}</td>
                <td>{{ booking.spot_number }}</td>
                <td>{{ formatDate(booking.parking_start) }}</td>
                <td>{{ formatDate(booking.parking_end) }}</td>
                <td>{{ booking.duration_minutes }} mins</td>
                <td>₹{{ booking.total_cost }}</td>
                <td>
                  <span class="badge bg-secondary">{{ booking.status }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "@/utils/api";

export default {
  name: "UserBookings",
  data() {
    return {
      activeBooking: null,
      pastBookings: [],
      loading: false,
    };
  },
  async created() {
    this.loadBookings();
  },
  methods: {
    async loadBookings() {
      this.loading = true;

      try {
        const user = JSON.parse(localStorage.getItem("user"));
        if (!user || !user.id) return;

        const res = await api.get(`/users/${user.id}/reservations`);
        const items = Array.isArray(res) ? res : (res.data || []);

        this.activeBooking = items.find((i) => i.status === "active") || null;
        this.pastBookings = items.filter((i) => i.status !== "active");
      } catch (err) {
        console.error(err);
      } finally {
        this.loading = false;
      }
    },

    async releaseSpot(id) {
      if (!confirm("Are you sure you want to release this spot?")) return;

      try {
        await api.post(`/reservations/end/${id}`);
        alert("Spot released successfully!");
        this.loadBookings(); // Reload data
      } catch (err) {
        alert(err?.response?.data?.message || "Failed to release spot");
      }
    },

    formatDate(date) {
      if (!date) return "N/A";
      return new Date(date).toLocaleString();
    },
  },
};
</script>
