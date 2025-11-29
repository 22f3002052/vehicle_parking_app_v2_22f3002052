<template>
  <div>
    <Navbar />

    <div class="container my-5">
      <section class="page-header text-center mb-5">
        <h2 class="fw-bold">Your Parking Summary</h2>
        <p class="text-muted">An overview of your recent parking activity and expenses.</p>
        <button class="btn btn-outline-primary mt-3" @click="exportCSV" :disabled="exporting_csv">
          <span v-if="exporting_csv" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
          <i v-else class="bi bi-file-earmark-spreadsheet me-2"></i>
          {{ exporting_csv ? 'Exporting...' : 'Export CSV History' }}
        </button>
      </section>

      <section class="key-stats-cards mb-5">
        <div class="row gy-4">
          <div class="col-md-4">
            <div class="card p-3 text-center h-100 shadow-sm">
              <div class="card-body">
                <p class="text-muted mb-2">Total Spent (All Time)</p>
                <h3 class="fw-bold">₹{{ totalSpent }}</h3>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card p-3 text-center h-100 shadow-sm">
              <div class="card-body">
                <p class="text-muted mb-2">Total Bookings (All Time)</p>
                <h3 class="fw-bold">{{ totalBookings }}</h3>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card p-3 text-center h-100 shadow-sm">
              <div class="card-body">
                <p class="text-muted mb-2">Active Reservation</p>
                <h3 class="fw-bold" v-if="activeReservation">{{ activeReservation.lot_name }}</h3>
                <h3 class="fw-bold text-muted" v-else>None</h3>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="charts-section">
        <div class="row g-4">
          <div class="col-lg-12">
            <div class="card p-4 h-100">
              <h5 class="fw-semibold mb-3">Daily Spending (Last 30 Days)</h5>
              <canvas id="dailySpendingChart"></canvas>
            </div>
          </div>
        </div>
      </section>

    </div>

    <Footer />
  </div>
</template>

<script>
import Navbar from '../../components/Navbar.vue';
import Footer from '../../components/Footer.vue';
import Chart from 'chart.js/auto';
import api from '../../utils/api';

export default {
  name: 'UserReportsPage',
  components: {
    Navbar,
    Footer
  },
  data() {
    return {
      exporting_csv: false, 
      totalSpent: 0,
      totalBookings: 0,
      activeReservation: null,
      dailySpending: [],
      chartInstance: null
    };
  },
  async mounted() {
    await this.fetchUserStats(); 
  },
  beforeUnmount() {
    if (this.chartInstance) {
      this.chartInstance.stop();
      this.chartInstance.destroy();
      this.chartInstance = null;
    }
  },
  methods: {
    async fetchUserStats() {
      const user = JSON.parse(localStorage.getItem('user'));

      if (!user) {
        this.$router.push('/login');
        return;
      }

      try {
        const data = await api.get(`/users/${user.id}/stats`);
        if (data) {
            this.totalSpent = data.total_spending;
            this.totalBookings = data.total_bookings;
            this.activeReservation = data.active_reservation;
            this.dailySpending = data.daily_spending;
            this.createChart();
        }

      } catch (error) {
        console.error('Error fetching stats:', error);
      }
    },

    createChart() {
      const ctx = document.getElementById('dailySpendingChart');
      if (!ctx) return;
      
      const labels = this.dailySpending.map(d => d.date);
      const data = this.dailySpending.map(d => d.spending);

      this.chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
          labels: labels,
          datasets: [{
            label: 'Spending (₹)',
            data: data,
            borderColor: 'rgba(54, 162, 235, 1)',
            backgroundColor: 'rgba(54, 162, 235, 0.2)',
            borderWidth: 2,
            fill: true,
            tension: 0.4
          }]
        },
        options: {
          responsive: true,
          scales: { y: { beginAtZero: true } }
        }
      });
    },

    async exportCSV() {
      this.exporting_csv = true;
      try {
        const res = await api.post('/export/csv', {}); 
        const task_id = res.task_id;

        const interval = setInterval(async () => {
          try {
            const statusRes = await api.get(`/export/csv/${task_id}`);
            
            if (statusRes.state && statusRes.state !== 'SUCCESS') {
               if (statusRes.state === 'FAILURE') {
                   clearInterval(interval);
                   this.exporting_csv = false;
                   alert('Export failed: ' + statusRes.status);
               }
               return;
            }
            
            clearInterval(interval);
            
            const fileBlob = await api.get(`/export/csv/${task_id}`, { responseType: 'blob' });
            const url = window.URL.createObjectURL(fileBlob);
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', `history_${task_id}.csv`);
            document.body.appendChild(link);
            link.click();
            link.remove();
            
            this.exporting_csv = false;
            alert("CSV downloaded successfully!");
            
          } catch (e) {
             console.log("Polling response might be file content", e);
             clearInterval(interval);
             try {
                 const fileBlob = await api.get(`/export/csv/${task_id}`, { responseType: 'blob' });
                 const url = window.URL.createObjectURL(fileBlob);
                 const link = document.createElement('a');
                 link.href = url;
                 link.setAttribute('download', `history_${task_id}.csv`);
                 document.body.appendChild(link);
                 link.click();
                 link.remove();
                 this.exporting_csv = false;
                 alert("CSV downloaded successfully!");
             } catch (err) {
                 console.error("Download failed", err);
                 this.exporting_csv = false;
                 alert("Failed to download file.");
             }
          }
        }, 1000);
        
      } catch (error) {
        console.error("Failed to start export:", error);
        this.exporting_csv = false;
        alert("Failed to start export: " + (error.message || error));
      }
    }
  }
};
</script>

<style scoped>
.card {
  border-radius: 0.75rem;
  border: 1px solid #e9ecef;
}
</style>
