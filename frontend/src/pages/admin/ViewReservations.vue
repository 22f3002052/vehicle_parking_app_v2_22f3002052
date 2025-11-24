<template>
  <div class="container my-5">
    <h2 class="fw-bold mb-4">All Reservations</h2>

    <div class="mb-3">
      <input
        type="text"
        v-model="search"
        class="form-control"
        placeholder="Search by user, vehicle, lot, or spot"
      />
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-else-if="error" class="alert alert-danger text-center">
      {{ error }}
    </div>

    <div v-else class="table-responsive">
      <table class="table table-hover align-middle">
        <thead class="table-light">
          <tr>
            <th>User</th>
            <th>Vehicle</th>
            <th>Lot</th>
            <th>Spot</th>
            <th>Start</th>
            <th>End</th>
            <th>Duration (min)</th>
            <th>Total Cost (₹)</th>
            <!-- <th>Status</th> -->
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in filteredReservations" :key="r.id">
            <td>{{ r.user?.name || "N/A" }}</td>
            <td>{{ r.vehicle_number || "N/A" }}</td>
            <td>{{ r.lot_name || "N/A" }}</td>
            <td>{{ r.spot_number || "N/A" }}</td>
            <td>{{ formatDate(r.parking_start) }}</td>
            <td>{{ r.parking_end ? formatDate(r.parking_end) : "—" }}</td>
            <td>{{ r.duration_minutes || "—" }}</td>
            <td>{{ r.total_cost || "—" }}</td>
            <!-- <td> -->
            <!--   <span -->
            <!--     :class="{ -->
            <!--       'badge bg-success': r.status === 'active', -->
            <!--       'badge bg-secondary': r.status !== 'active', -->
            <!--     }" -->
            <!--   > -->
            <!--     {{ r.status }} -->
            <!--   </span> -->
            <!-- </td> -->
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import api from "@/utils/api";

export default {
  name: "AdminReservations",
  data() {
    return {
      reservations: [],
      loading: false,
      error: "",
      search: "",
    };
  },
  computed: {
    filteredReservations() {
      const q = this.search.toLowerCase();
      return this.reservations.filter(
        (r) =>
          r.user?.name?.toLowerCase().includes(q) ||
          r.vehicle_number?.toLowerCase().includes(q) ||
          r.lot_name?.toLowerCase().includes(q) ||
          String(r.spot_number).includes(q),
      );
    },
  },
  methods: {
    fetchReservations() {
      this.loading = true;
      api
        .get("/reservations")
        .then((res) => {
          this.reservations = res.data || res;
        })
        .catch(() => {
          this.error = "Failed to load reservations.";
        })
        .finally(() => {
          this.loading = false;
        });
    },
    formatDate(isoString) {
      if (!isoString) return "N/A";
      const options = {
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      };
      return new Date(isoString).toLocaleString(undefined, options);
    },
  },
  created() {
    this.fetchReservations();
  },
};
</script>

<style scoped>
.table {
  min-width: 1000px;
}
</style>
