<template>
  <div class="container py-5" style="max-width: 720px">
    <div class="card shadow-sm">
      <div class="card-body">
        <h3 class="card-title mb-3 text-center">Create Account</h3>

        <form @submit.prevent="submitSignup" novalidate>
          <div class="row g-3">
            <div class="col-12 col-md-6">
              <label class="form-label" for="name">Full name</label>
              <input
                id="name"
                v-model="name"
                type="text"
                class="form-control"
                placeholder="First name"
                required
              />
            </div>

            <div class="col-12 col-md-6">
              <label class="form-label" for="email">Email</label>
              <input
                id="email"
                v-model="email"
                type="email"
                class="form-control"
                placeholder="user@gmail.com"
                required
              />
            </div>

            <div class="col-12 col-md-6">
              <label class="form-label" for="password">Password</label>
              <input
                id="password"
                v-model="password"
                type="password"
                class="form-control"
                placeholder="••••••••"
                required
              />
            </div>

            <div class="col-12 col-md-6">
              <label class="form-label" for="confirmPassword"
                >Confirm password</label
              >
              <input
                id="confirmPassword"
                v-model="confirmPassword"
                type="password"
                class="form-control"
                placeholder="••••••••"
                required
              />
            </div>

            <div class="col-12" v-if="error">
              <div class="text-danger small mb-2">{{ error }}</div>
            </div>

            <div class="col-12 d-grid">
              <button
                class="btn btn-primary btn-lg"
                :disabled="loading"
                type="submit"
              >
                <span
                  v-if="loading"
                  class="spinner-border spinner-border-sm me-2"
                ></span>
                {{ loading ? "Creating account…" : "Sign Up" }}
              </button>
            </div>

            <div class="col-12 text-center">
              <small class="text-muted">
                Already have an account?
                <router-link to="/login">Login</router-link>
              </small>
            </div>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import api from "@/utils/api";
import { useUserStore } from "@/stores/user";

export default {
  name: "SignupPage",

  data() {
    return {
      name: "",
      email: "",
      password: "",
      confirmPassword: "",
      loading: false,
      error: "",
      userStore: null,
    };
  },

  created() {
    this.userStore = useUserStore();
  },

  methods: {
    async submitSignup() {
      this.error = "";

      if (this.password !== this.confirmPassword) {
        this.error = "Passwords do not match";
        return;
      }

      this.loading = true;

      try {
        const payload = {
          name: this.name,
          email: this.email.toLowerCase(),
          password: this.password,
          role: "user", // backend only allows "user"
        };

        await api.post("/auth/register", payload);

        alert("Signup successful! Please login.");
        this.$router.push("/login");
      } catch (err) {
        this.error =
          err?.response?.data?.message ||
          err?.message ||
          "Signup failed. Try again.";
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>

<style scoped>
.card {
  border-radius: 12px;
}

input::placeholder {
  color: #adb5bd;
}

button[disabled] {
  opacity: 0.7;
  cursor: not-allowed;
}
</style>
