<template>
  <div class="d-flex justify-content-center align-items-center vh-100 bg-light">
    <div class="p-4 w-100" style="max-width: 500px">
      <h3 class="text-center mb-4">Edit Profile</h3>

      <form @submit.prevent="updateProfile">
        <div v-if="isUser" class="mb-3">
          <label class="form-label">Full Name</label>
          <input v-model="fullName" type="text" class="form-control" required />
        </div>

        <div v-if="isUser" class="mb-3">
          <label class="form-label">Email</label>
          <input v-model="email" type="email" class="form-control" required />
        </div>

        <div class="mb-3">
          <label class="form-label">New Password</label>
          <input
            v-model="password"
            type="password"
            class="form-control"
            placeholder="Leave blank to keep current password"
          />
        </div>

        <button type="submit" class="btn btn-primary w-100">
          Save Profile
        </button>
      </form>
    </div>
  </div>
</template>

<script>
import { useUserStore } from "@/stores/user";
import api from "@/utils/api";

export default {
  name: "EditProfile",
  data() {
    return {
      fullName: "",
      email: "",
      password: "",
    };
  },
  computed: {
    userStore() {
      return useUserStore();
    },
    isUser() {
      return this.userStore.user?.role === "user";
    },
    isAdmin() {
      return this.userStore.user?.role === "admin";
    },
  },
  methods: {
    async updateProfile() {
      try {
        const payload = {};

        if (this.isUser) {
          payload.full_name = this.fullName;
          payload.email = this.email;
        }
        if (this.password) {
          payload.password = this.password;
        }

        const endpoint = this.isUser ? "/user/profile" : "/admin/profile";

        const res = await api.put(endpoint, payload, {
          headers: { "Content-Type": "application/json" },
        });

        alert(res.data.message || "Profile updated successfully");

        const redirectPath = this.isUser
          ? "/user/dashboard"
          : "/admin/dashboard";
        this.$router.push(redirectPath);
      } catch (err) {
        console.error(err);
        alert(err.response?.data?.message || "Failed to update profile");
      }
    },
  },
  mounted() {
    if (this.isUser && this.userStore.user) {
      const { user } = this.userStore;
      this.fullName = user.name || "";
      this.email = user.email || "";
    }
  },
};
</script>

<style scoped>
.btn-primary {
  background-color: #0d6efd;
  border-color: #0d6efd;
}

.btn-primary:hover {
  background-color: #0b5ed7;
  border-color: #0a58ca;
}
</style>
