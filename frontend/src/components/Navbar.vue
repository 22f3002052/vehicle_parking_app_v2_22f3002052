<template>
  <nav class="navbar navbar-expand-lg navbar-light bg-white shadow-sm">
    <div class="container">
      <router-link class="navbar-brand fw-bold" to="/">ParkingApp</router-link>

      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#mainNav"
        aria-controls="mainNav"
        aria-expanded="false"
        aria-label="Toggle navigation"
      >
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse" id="mainNav">
        <ul class="navbar-nav me-auto mb-2 mb-lg-0">
          <li class="nav-item" v-if="isAuthenticated && role === 'user'">
            <router-link class="nav-link" to="/user/dashboard"
              >Dashboard</router-link
            >
          </li>

          <li class="nav-item" v-if="isAuthenticated && role === 'user'">
            <router-link class="nav-link" to="/user/bookings"
              >Parking History</router-link
            >
          </li>

          <li class="nav-item" v-if="isAuthenticated && role === 'user'">
            <router-link class="nav-link" to="/user/summary"
              >Summary</router-link
            >
          </li>

          <li class="nav-item" v-if="isAuthenticated && role === 'admin'">
            <router-link class="nav-link" to="/admin/dashboard"
              >Dashboard</router-link
            >
          </li>

          <li class="nav-item" v-if="isAuthenticated && role === 'admin'">
            <router-link class="nav-link" to="/admin/users">Users</router-link>
          </li>

          <li class="nav-item" v-if="isAuthenticated && role === 'admin'">
            <router-link class="nav-link" to="/admin/reservations"
              >Reservations</router-link
            >
          </li>
          <li class="nav-item" v-if="isAuthenticated && role === 'admin'">
            <router-link class="nav-link" to="/admin/summary"
              >Summary</router-link
            >
          </li>
        </ul>

        <ul class="navbar-nav ms-auto mb-2 mb-lg-0 align-items-center">
          <template v-if="!isAuthenticated">
            <li class="nav-item me-2">
              <router-link class="btn btn-outline-primary btn-sm" to="/login"
                >Login</router-link
              >
            </li>
            <li class="nav-item">
              <router-link class="btn btn-primary btn-sm" to="/signup"
                >Sign up</router-link
              >
            </li>
          </template>

          <template v-else>
            
          </template>
        </ul>
        <div class="d-flex align-items-center ms-3" v-if="isAuthenticated">
            <button class="btn btn-outline-danger btn-sm" @click="handleLogout">
                <i class="bi bi-box-arrow-right me-1"></i>Logout
            </button>
        </div>
      </div>
    </div>
  </nav>
</template>

<script>
import { useUserStore } from "@/stores/user";

export default {
  name: "Navbar",

  setup() {
    const userStore = useUserStore();
    return { userStore };
  },

  computed: {
    isAuthenticated() {
      return this.userStore?.isAuthenticated ?? false;
    },
    role() {
      return (
        this.userStore?.user?.role || localStorage.getItem("userRole") || null
      );
    },
    displayName() {
      if (!this.userStore?.user) return "Account";
      return this.userStore.user.name || this.userStore.user.email;
    },
    userInitial() {
      const name = this.userStore?.user?.name || this.userStore?.user?.email;
      return name ? name.charAt(0).toUpperCase() : "U";
    },
  },

  methods: {
    handleLogout() {
      this.userStore.logout();
      this.$router.push("/login");
    },
  },
};
</script>

<style scoped>
.navbar-brand {
  letter-spacing: 0.3px;
}

.dropdown-toggle::after {
  margin-left: 0.45rem;
}

.dropdown-menu {
  box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
}
</style>
