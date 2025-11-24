<template>
  <div class="container my-5">
    <h2 class="fw-bold mb-4">All Users</h2>

    <div class="mb-3">
      <input
        type="text"
        v-model="search"
        class="form-control"
        placeholder="Search by name or email"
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
            <th>User ID</th>
            <th>Full Name</th>
            <th>Email</th>
            <th>Registered On</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in filteredUsers" :key="user.id">
            <td>{{ user.id }}</td>
            <td>{{ user.name || "N/A" }}</td>
            <td>{{ user.email || "N/A" }}</td>
            <td>{{ formatDate(user.created_at) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import api from "@/utils/api";

export default {
  name: "AdminUsers",
  data() {
    return {
      users: [],
      loading: false,
      error: "",
      search: "",
    };
  },
  computed: {
    filteredUsers() {
      const q = this.search.toLowerCase();
      return this.users.filter(
        (u) =>
          u.full_name?.toLowerCase().includes(q) ||
          u.email?.toLowerCase().includes(q) ||
          u.phone?.toLowerCase().includes(q) ||
          u.pin_code?.toLowerCase().includes(q),
      );
    },
  },
  methods: {
    fetchUsers() {
      this.loading = true;
      api
        .get("/users")
        .then((res) => {
          this.users = res.data || res;
        })
        .catch(() => {
          this.error = "Failed to load users.";
        })
        .finally(() => {
          this.loading = false;
        });
    },
    formatDate(isoString) {
      if (!isoString) return "N/A";
      const options = { year: "numeric", month: "short", day: "numeric" };
      return new Date(isoString).toLocaleDateString(undefined, options);
    },
  },
  created() {
    this.fetchUsers();
  },
};
</script>

<style scoped>
.table {
  min-width: 900px;
}
</style>
