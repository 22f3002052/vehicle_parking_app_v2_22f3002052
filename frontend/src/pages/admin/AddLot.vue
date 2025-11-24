<template>
  <div class="container my-5">
    <h2 class="fw-bold mb-4">Add New Parking Lot</h2>

    <div class="card p-4 shadow-sm">
      <div class="mb-3">
        <label class="form-label">Lot Name</label>
        <input v-model="form.name" class="form-control" />
      </div>

      <div class="mb-3">
        <label class="form-label">Address</label>
        <input v-model="form.address" class="form-control" />
      </div>

      <div class="mb-3">
        <label class="form-label">Pincode</label>
        <input v-model="form.pincode" class="form-control" />
      </div>

      <div class="mb-3">
        <label class="form-label">Price per Hour (₹)</label>
        <input
          type="number"
          v-model="form.price_per_hour"
          class="form-control"
        />
      </div>

      <div class="mb-3">
        <label class="form-label">Total Spots</label>
        <input type="number" v-model="form.max_spots" class="form-control" />
      </div>

      <button class="btn btn-primary w-100" @click="submit">Create Lot</button>
    </div>

    <div v-if="error" class="alert alert-danger mt-3">{{ error }}</div>
  </div>
</template>

<script>
import api from "@/utils/api";

export default {
  data() {
    return {
      form: {
        name: "",
        address: "",
        pincode: "",
        price_per_hour: "",
        max_spots: "",
      },
      error: "",
    };
  },

  methods: {
    submit() {
      api
        .post("/lots", this.form)
        .then(() => this.$router.push("/admin/dashboard"))
        .catch((err) => (this.error = err.message || "Failed to create"));
    },
  },
};
</script>
