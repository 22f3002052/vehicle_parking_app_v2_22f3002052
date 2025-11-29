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
            <th>Status</th>
            <th>Actions</th>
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
            <td>
              <span
                :class="{
                  'badge bg-success': r.status === 'active',
                  'badge bg-secondary': r.status === 'completed',
                  'badge bg-danger': r.status === 'cancelled',
                }"
              >
                {{ r.status }}
              </span>
            </td>
            <td>
              <button
                v-if="r.status === 'active'"
                class="btn btn-sm btn-danger"
                @click="confirmCancel(r)"
                :disabled="cancelling === r.id"
              >
                <span v-if="cancelling === r.id" class="spinner-border spinner-border-sm me-1"></span>
                {{ cancelling === r.id ? 'Cancelling...' : 'Cancel' }}
              </button>
              <span v-else class="text-muted">—</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Cancel Confirmation Modal -->
    <div
      class="modal fade"
      id="cancelModal"
      tabindex="-1"
      aria-labelledby="cancelModalLabel"
      aria-hidden="true"
      ref="cancelModal"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title" id="cancelModalLabel">Confirm Cancellation</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <p>Are you sure you want to cancel this reservation?</p>
            <div v-if="selectedReservation" class="alert alert-info">
              <strong>User:</strong> {{ selectedReservation.user?.name }}<br />
              <strong>Vehicle:</strong> {{ selectedReservation.vehicle_number }}<br />
              <strong>Lot:</strong> {{ selectedReservation.lot_name }}<br />
              <strong>Spot:</strong> {{ selectedReservation.spot_number }}
            </div>
            <p class="text-muted small">The parking spot will be freed and the user will not be charged.</p>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button type="button" class="btn btn-danger" @click="cancelReservation">Cancel Reservation</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "@/utils/api";
import { Modal } from "bootstrap";

export default {
  name: "AdminReservations",
  data() {
    return {
      reservations: [],
      loading: false,
      error: "",
      search: "",
      selectedReservation: null,
      modalInstance: null,
      cancelling: null,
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
    confirmCancel(reservation) {
      this.selectedReservation = reservation;
      this.modalInstance.show();
    },
    async cancelReservation() {
      if (!this.selectedReservation) return;

      const reservationId = this.selectedReservation.id;
      this.cancelling = reservationId;

      try {
        await api.post(`/admin/reservation/${reservationId}/cancel`);
        this.modalInstance.hide();
        this.fetchReservations();
        alert("Reservation cancelled successfully!");
      } catch (err) {
        alert(err.response?.data?.error || "Failed to cancel reservation.");
      } finally {
        this.cancelling = null;
        this.selectedReservation = null;
      }
    },
  },
  mounted() {
    this.modalInstance = new Modal(this.$refs.cancelModal);
    this.fetchReservations();
  },
};
</script>

<style scoped>
.table {
  min-width: 1200px;
  font-size: 0.95rem;
}

.table th {
  font-weight: 600;
  color: #495057;
  border-bottom: 2px solid #dee2e6;
}

.table td {
  vertical-align: middle;
}

.table-hover tbody tr:hover {
  background-color: #f8f9fa;
}

.btn-sm {
  padding: 0.25rem 0.75rem;
  font-size: 0.875rem;
}

.badge {
  font-size: 0.85rem;
  padding: 0.35em 0.65em;
  font-weight: 500;
}
</style>
