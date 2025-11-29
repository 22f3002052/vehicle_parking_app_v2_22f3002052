<template>
  <div>
    <div class="container my-5">
      <div class="mb-4">
        <router-link
          to="/admin/dashboard"
          class="text-decoration-none text-primary fw-semibold"
        >
          <i class="bi bi-arrow-left-circle me-2"></i>Back to Admin Dashboard
        </router-link>
      </div>

      <section class="text-center mb-5">
        <h2 class="fw-bold">Admin Summary</h2>
        <p class="text-muted">
          An overview of parking lot performance, users, and overall statistics.
        </p>
        <button class="btn btn-primary mt-3" @click="exportCSV" :disabled="exporting_csv">
          <span v-if="exporting_csv" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
          <i v-else class="bi bi-file-earmark-spreadsheet me-2"></i>
          {{ exporting_csv ? 'Generating Report...' : 'Export CSV' }}
        </button>
      </section>

      <div v-if="loading" class="text-center my-5">
        <div class="spinner-border text-primary" role="status"></div>
        <p class="mt-2 text-muted">Fetching data...</p>
      </div>

      <div v-else-if="error" class="alert alert-danger text-center my-5">
        {{ error }}
      </div>

      <div v-else>
        <div class="row g-4 mb-5">
          <div
            class="col-md-4 col-lg-3"
            v-for="(item, index) in summaryCards"
            :key="index"
          >
            <div class="card text-center shadow-sm p-3 h-100">
              <h5 class="fw-bold">{{ item.label }}</h5>
              <p class="display-6 fw-semibold mb-0">{{ item.value }}</p>
            </div>
          </div>
        </div>

        <div class="row g-4">
          <div class="col-lg-6">
            <div class="card p-4 h-100">
              <h5 class="fw-semibold mb-3 text-center">
                Top Performing Lots (Utilization %)
              </h5>
              <div class="chart-container">
                <canvas id="topLotsChart"></canvas>
              </div>
            </div>
          </div>
          <div class="col-lg-6">
            <div class="card p-4 h-100">
              <h5 class="fw-semibold mb-3 text-center">
                Revenue by Lot Distribution
              </h5>
              <div class="chart-container">
                <canvas id="revenueChart"></canvas>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "@/utils/api";
import Chart from "chart.js/auto";

export default {
  name: "AdminSummaryPage",
  data() {
    return {
      loading: true,
      error: null,
      summary: {},
      lotUtilization: [],
      revenueByLot: [],
      topLotsChartInstance: null,
      revenueChartInstance: null,
      exporting_csv: false,
    };
  },
  computed: {
    summaryCards() {
      return [
        { label: "Total Lots", value: this.summary.total_lots || 0 },
        { label: "Total Spots", value: this.summary.total_spots || 0 },
        { label: "Available Spots", value: this.summary.available_spots || 0 },
        { label: "Occupied Spots", value: this.summary.occupied_spots || 0 },
        { label: "Total Users", value: this.summary.total_users || 0 },
        {
          label: "Parking Utilization",
          value: `${this.summary.parking_utilization || 0}%`,
        },
        {
          label: "Total Revenue",
          value: `₹${this.summary.total_revenue || 0}`,
        },
      ];
    },
  },
  async mounted() {
    await this.fetchSummaryData();
    if (!this.error) {
      this.$nextTick(() => {
        this.createTopLotsChart();
        this.createRevenueChart();
      });
    }
  },
  beforeUnmount() {
    if (this.topLotsChartInstance) {
      this.topLotsChartInstance.stop();
      this.topLotsChartInstance.destroy();
      this.topLotsChartInstance = null;
    }
    if (this.revenueChartInstance) {
      this.revenueChartInstance.stop();
      this.revenueChartInstance.destroy();
      this.revenueChartInstance = null;
    }
  },
  methods: {
    async fetchSummaryData() {
      this.loading = true;
      this.error = null;
      try {
        const data = await api.get("/admin/stats");

        this.summary = {
          total_lots: data.total_lots,
          total_spots: data.total_spots,
          available_spots: data.available_spots,
          occupied_spots: data.occupied_spots,
          total_users: data.total_users,
          parking_utilization: data.parking_utilization,
          total_revenue: data.total_revenue,
        };

        this.lotUtilization = (data.top_performing_lots || []).map((lot) => ({
          name: lot.name,
          utilization: Math.round((lot.occupied_spots / lot.total_spots) * 100),
        }));

        this.revenueByLot = data.revenue_by_lot || [];
      } catch (err) {
        console.error(err);
        this.error = "Failed to fetch admin summary data.";
      } finally {
        this.loading = false;
      }
    },

    createTopLotsChart() {
      const ctx = document.getElementById("topLotsChart");
      if (!ctx) return;

      if (this.topLotsChartInstance) {
        this.topLotsChartInstance.destroy();
      }

      this.topLotsChartInstance = new Chart(ctx, {
        type: "bar",
        data: {
          labels: this.lotUtilization.map((l) => l.name),
          datasets: [
            {
              label: "Utilization %",
              data: this.lotUtilization.map((l) => l.utilization),
              backgroundColor: "rgba(46, 204, 113, 0.7)",
              borderColor: "rgba(46, 204, 113, 1)",
              borderWidth: 1,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
          },
          scales: {
            y: {
              beginAtZero: true,
              max: 100,
              ticks: { stepSize: 20 },
            },
          },
        },
      });
    },

    createRevenueChart() {
      const ctx = document.getElementById("revenueChart");
      if (!ctx) return;

      if (this.revenueChartInstance) {
        this.revenueChartInstance.destroy();
      }

      this.revenueChartInstance = new Chart(ctx, {
        type: "doughnut",
        data: {
          labels: this.revenueByLot.map((l) => l.name),
          datasets: [
            {
              label: "Revenue (₹)",
              data: this.revenueByLot.map((l) => l.revenue),
              backgroundColor: [
                "rgba(52, 152, 219, 0.7)",
                "rgba(155, 89, 182, 0.7)",
                "rgba(241, 196, 15, 0.7)",
                "rgba(230, 126, 34, 0.7)",
                "rgba(231, 76, 60, 0.7)",
                "rgba(46, 204, 113, 0.7)",
              ],
              borderWidth: 1,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
        },
      });
    },

    async exportCSV() {
      this.exporting_csv = true;
      try {
        const res = await api.post('/export/csv', { report_type: 'admin_lots' });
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
            
            // Success (file content or state=SUCCESS)
            clearInterval(interval);
            
            const fileBlob = await api.get(`/export/csv/${task_id}`, { responseType: 'blob' });
            const url = window.URL.createObjectURL(fileBlob);
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', `admin_report_${task_id}.csv`);
            document.body.appendChild(link);
            link.click();
            link.remove();
            
            this.exporting_csv = false;
            alert("CSV downloaded successfully!");
            
          } catch (e) {
            // Fallback if polling returns file content and throws error (though api.js handles it now)
             console.log("Polling response might be file content", e);
             clearInterval(interval);
             try {
                 const fileBlob = await api.get(`/export/csv/${task_id}`, { responseType: 'blob' });
                 const url = window.URL.createObjectURL(fileBlob);
                 const link = document.createElement('a');
                 link.href = url;
                 link.setAttribute('download', `admin_report_${task_id}.csv`);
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
        alert("Failed to start export.");
      }
    },
  },
};
</script>

<style scoped>
.card {
  border-radius: 0.75rem;
  border: 1px solid #e9ecef;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  transition: all 0.2s ease-in-out;
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 16px rgba(0, 0, 0, 0.1);
}

.card h5 {
  font-size: 1rem;
}

.card p {
  font-size: 1.5rem;
}

.chart-container {
  position: relative;
  height: 300px;
  width: 100%;
}

#topLotsChart,
#revenueChart {
  max-height: 100%;
}
</style>
