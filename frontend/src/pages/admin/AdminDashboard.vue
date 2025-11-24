<template>
  <div class="container my-5">
    <div class="text-center mb-5">
      <h2 class="fw-bold">Manage Parking Lots</h2>
      <p class="text-muted">
        View, edit or delete parking lots and inspect their spots.
      </p>
    </div>

    <div class="mb-4 d-flex justify-content-between">
      <input
        v-model="search"
        type="text"
        class="form-control w-50"
        placeholder="Search lots by name or address"
      />
      <button class="btn btn-primary ms-3" @click="goToAddLot">
        Add New Lot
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
        v-if="filteredLots.length === 0"
        class="col-12 text-center text-muted fs-5 py-5"
      >
        No parking lots found.
      </div>

      <div v-for="lot in filteredLots" :key="lot.id" class="col-lg-4 col-md-6">
        <div class="card h-100 parking-card">
          <div
            class="icon-box d-flex align-items-center justify-content-center"
          >
            <i class="bi bi-car-front-fill fs-1 text-primary"></i>
          </div>

          <div class="card-body d-flex flex-column">
            <h5 class="fw-bold">{{ lot.name }}</h5>

            <p class="text-muted small mb-3">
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

            <div class="d-flex gap-2 mt-auto">
              <button
                class="btn btn-outline-secondary w-100"
                @click.stop="viewSpots(lot.id)"
              >
                <i class="bi bi-eye"></i>
              </button>
              <button
                class="btn btn-outline-primary w-100"
                @click.stop="editLot(lot.id)"
              >
                <i class="bi bi-pencil"></i>
              </button>
              <button
                class="btn btn-outline-danger w-100"
                @click.stop="deleteLot(lot.id)"
              >
                <i class="bi bi-trash"></i>
              </button>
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
  name: "AdminDashboard",
  data() {
    return {
      lots: [],
      loading: false,
      error: "",
      search: "",
    };
  },

  computed: {
    filteredLots() {
      const q = this.search.toLowerCase();
      return this.lots.filter(
        (l) =>
          l.name.toLowerCase().includes(q) ||
          l.address.toLowerCase().includes(q),
      );
    },
  },

  created() {
    this.loading = true;
    api
      .get("/lots")
      .then((response) => {
        const data = response.data || response;
        this.lots = data.map((l) => ({
          id: l.id,
          name: l.name,
          address: l.address,
          price_per_hour: l.price_per_hour,
          available_spots: l.available_spots ?? l.max_spots ?? 0,
          ...l,
        }));
      })
      .catch(() => {
        this.error = "Failed to load lots.";
      })
      .finally(() => {
        this.loading = false;
      });
  },

  methods: {
    viewSpots(id) {
      this.$router.push(`/admin/lots/${id}/spots`);
    },
    editLot(id) {
      this.$router.push(`/admin/update_lot/${id}`);
    },
    goToAddLot() {
      this.$router.push("/admin/add_lot");
    },
    deleteLot(id) {
      if (!confirm("Delete this parking lot?")) return;
      api
        .delete(`/lots/${id}`)
        .then(() => {
          this.lots = this.lots.filter((l) => l.id !== id);
        })
        .catch(() => {
          this.error = "Failed to delete lot.";
        });
    },
  },
};
</script>

<style scoped>
.parking-card {
  border: 1px solid #e9ecef;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border-radius: 0.75rem;
  transition: 0.3s ease;
}
.parking-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}
.icon-box {
  height: 180px;
  background: #f8f9fa;
  border-bottom: 1px solid #e5e5e5;
}
</style>
