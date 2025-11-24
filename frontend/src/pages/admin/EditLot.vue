<template>
  <div class="container my-5">
    <h2 class="fw-bold mb-4">Edit Parking Lot</h2>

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

      <button class="btn btn-primary w-100" @click="submit">Edit Lot</button>
    </div>

    <div v-if="error" class="alert alert-danger mt-3">{{ error }}</div>
  </div>
</template>

<script>
import api from "@/utils/api";

export default {
  data() {
    return {
      id: null,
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

  created() {
    this.id = this.$route.params.id;
    api.get(`/lots/${this.id}`).then((res) => {
      const l = res.data || res;
      this.form = { ...l };
    });
  },

  methods: {
    submit() {
      api
        .put(`/lots/${this.id}`, this.form)
        .then(() => this.$router.push("/admin/dashboard"))
        .catch((err) => (this.error = err.message || "Update failed"));
    },
  },
};
</script>
