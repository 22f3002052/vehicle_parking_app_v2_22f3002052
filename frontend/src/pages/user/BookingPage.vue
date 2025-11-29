<template>
  <div>
    <div class="container my-5">
      <div class="row g-5">
        <div class="col-lg-7">
          <h2 class="fw-bold mb-4">Complete Your Booking</h2>

          <div class="card p-4">
            <div class="btn-group w-100 mb-4" role="group">
              <input
                type="radio"
                class="btn-check"
                name="bookingType"
                id="hourly"
                value="hourly"
                v-model="bookingDetails.type"
                autocomplete="off"
                checked
              />
              <label class="btn btn-outline-primary" for="hourly">Hourly</label>
              <!--
              <input type="radio" class="btn-check" name="bookingType" id="monthly" value="monthly" v-model="bookingDetails.type" autocomplete="off">
              <label class="btn btn-outline-primary" for="monthly">Monthly</label>
              <input type="radio" class="btn-check" name="bookingType" id="permanent" value="permanent" v-model="bookingDetails.type" autocomplete="off">
              <label class="btn btn-outline-primary" for="permanent">Permanent</label>
              -->
            </div>

            <form @submit.prevent="handleBooking">
              <div class="mb-4">
                <h5 class="fw-semibold">Parking Lot</h5>
                <p v-if="isLoading" class="text-muted mb-0">
                  Loading details...
                </p>
                <p v-else class="text-muted mb-0">
                  {{ selectedLot.name }} - {{ selectedLot.address }}
                </p>
              </div>

              <div v-if="bookingDetails.type === 'hourly'">
                <div class="row">
                  <!--
                  <div class="col-md-4 mb-3"><label for="bookingDate" class="form-label fw-semibold">Date</label><input type="date" class="form-control" id="bookingDate" v-model="bookingDetails.date" :min="getTodayString()" required></div>
                  <div class="col-md-4 mb-3"><label for="startTime" class="form-label fw-semibold">Start Time</label><input type="time" class="form-control" id="startTime" v-model="bookingDetails.startTime" required></div>
                  <div class="col-md-4 mb-3"><label for="endTime" class="form-label fw-semibold">End Time</label><input type="time" class="form-control" id="endTime" v-model="bookingDetails.endTime" required></div>
                  -->
                  <div class="alert alert-info">
                    <i class="bi bi-info-circle me-2"></i>
                    Booking starts immediately upon confirmation. You will be
                    charged based on the duration when you release the spot.
                  </div>
                </div>
              </div>

              <div class="mb-4">
                <label for="vehicleNumber" class="form-label fw-semibold"
                  >Vehicle Number</label
                >
                <input
                  type="text"
                  class="form-control"
                  id="vehicleNumber"
                  placeholder="e.g., MH 12 AB 1234"
                  v-model="bookingDetails.vehicleNumber"
                  required
                />
              </div>

              <div v-if="errorMessage" class="alert alert-danger small p-2">
                {{ errorMessage }}
              </div>

              <hr />
              <div class="d-grid mt-4">
                <button
                  type="submit"
                  class="btn btn-primary btn-lg"
                  :disabled="!isBookingValid || isLoading"
                >
                  <span
                    v-if="isLoading"
                    class="spinner-border spinner-border-sm"
                  ></span>
                  <span v-else>Book Now</span>
                </button>
              </div>
            </form>
          </div>
        </div>

        <div class="col-lg-5">
          <h4 class="fw-bold mb-4">Summary</h4>
          <div class="card mb-4">
            <img
              :src="selectedLot.imageUrl"
              class="img-fluid rounded"
              :alt="selectedLot.name"
            />
          </div>
          <div class="card p-3">
            <ul class="list-group list-group-flush">
              <li class="list-group-item d-flex justify-content-between">
                <span>Rate</span><strong>{{ appliedRateText }}</strong>
              </li>
              <!-- <li class="list-group-item d-flex justify-content-between"><span>Parking Duration</span><strong>{{ parkingDurationText }}</strong></li> -->
              <!-- <li class="list-group-item d-flex justify-content-between bg-light"><span class="fw-bold">Estimated Cost</span><strong class="text-primary fs-5">₹{{ totalCost }}</strong></li> -->
            </ul>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="bookingSuccessModal" tabindex="-1">
      <div class="modal-dialog modal-dialog-centered text-center">
        <div class="modal-content">
          <div class="modal-body p-4 position-relative">
            <button
              type="button"
              class="btn-close position-absolute top-0 end-0 m-3"
              data-bs-dismiss="modal"
              aria-label="Close"
            ></button>
            <i class="bi bi-check-circle-fill text-success display-1 mb-3"></i>
            <h3 class="fw-bold">Booking Successful!</h3>
            <p class="text-muted">
              Your parking spot has been confirmed. You can view the details in
              your dashboard.
            </p>
            <button
              type="button"
              class="btn btn-primary mt-2"
              @click="goToDashboard"
            >
              Go to Dashboard
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import Navbar from "../../components/Navbar.vue";
import Footer from "../../components/Footer.vue";
import axios from "axios";
import { Modal } from "bootstrap";

export default {
  name: "BookingPage",
  components: {
    Navbar,
    Footer,
  },
  data() {
    return {
      selectedLot: {},
      bookingDetails: {
        type: "hourly",
        vehicleNumber: "",
      },
      isLoading: false,
      errorMessage: "",
      successModal: null,
    };
  },
  created() {
    const lotId = this.$route.params.id;
    if (lotId) {
      this.fetchLotDetails(lotId);
    } else {
      this.errorMessage = "No parking lot selected.";
    }
  },
  mounted() {
    const modalEl = document.getElementById("bookingSuccessModal");
    if (modalEl) {
      this.successModal = new Modal(modalEl);
    }
  },
  computed: {
    appliedRateText() {
      if (!this.selectedLot.price_per_hour) return "N/A";
      return `₹${this.selectedLot.price_per_hour}/hr`;
    },
    isBookingValid() {
      return this.bookingDetails.vehicleNumber.trim() !== "";
    },
  },
  methods: {
    async fetchLotDetails(lotId) {
      this.isLoading = true;
      try {
        const token = localStorage.getItem("access_token");
        const response = await axios.get(
          `http://127.0.0.1:5000/api/lots/${lotId}`,
          {
            headers: token ? { "Authentication-Token": token } : {},
          },
        );
        const lot = response.data;
        if (lot) {
          this.selectedLot = lot;
          this.selectedLot.imageUrl = `https://via.placeholder.com/600x400/A7C7E7/FFFFFF?text=${lot.name.replace(/\s/g, "+")}`;
        } else {
          this.errorMessage = "Parking lot not found.";
        }
      } catch (error) {
        console.error("Failed to fetch lot details:", error);
        this.errorMessage =
          "Could not load parking lot details. Please check your network or server.";
      } finally {
        this.isLoading = false;
      }
    },
    async handleBooking() {
      this.isLoading = true;
      this.errorMessage = "";

      if (!this.selectedLot || !this.selectedLot.id) {
        this.errorMessage =
          "Could not find parking lot details. Please go back and select a lot again.";
        this.isLoading = false;
        return;
      }

      if (!this.isBookingValid) {
        this.errorMessage = "Please ensure all booking details are valid.";
        this.isLoading = false;
        return;
      }

      const token = localStorage.getItem("access_token");
      const user = JSON.parse(localStorage.getItem("user"));

      if (!token || !user) {
        this.errorMessage = "You must be logged in to make a booking.";
        this.isLoading = false;
        return;
      }

      try {
        const payload = {
          lot_id: this.selectedLot.id,
          user_id: user.id,
          vehicle_number: this.bookingDetails.vehicleNumber,
        };

        const apiUrl = `http://127.0.0.1:5000/api/reservation/quick-book`;
        const response = await axios.post(apiUrl, payload, {
          headers: {
            "Authentication-Token": token,
            "Content-Type": "application/json",
          },
        });

        if (response.status === 201 || response.status === 200) {
          console.log("Booking successful:", response.data);
          if (this.successModal) {
            this.successModal.show();
          }
        }
      } catch (err) {
        if (err.response && err.response.data) {
          this.errorMessage =
            err.response.data.message || "Booking failed. Please try again.";
        } else {
          this.errorMessage =
            "An unknown error occurred. Make sure your backend server is running and accessible.";
        }
        console.error("Booking failed:", err);
      } finally {
        this.isLoading = false;
      }
    },
    goToDashboard() {
      if (this.successModal) {
        this.successModal.hide();
      }
      this.$router.push("/user/dashboard");
    },
  },
};
</script>

<style scoped>
.card {
  border: 1px solid #e9ecef;
  border-radius: 0.75rem;
}
.list-group-item {
  background-color: transparent;
  padding-left: 0;
  padding-right: 0;
}
</style>
