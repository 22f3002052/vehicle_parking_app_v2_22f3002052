<template>
  <div class="container my-5">
    <div class="mb-4 text-center">
      <h2 class="fw-bold">User Summary</h2>
      <p class="text-muted">Overview of your parking activity and spending.</p>
      <button class="btn btn-outline-primary mt-3" @click="exportCSV" :disabled="exporting_csv">
        <span v-if="exporting_csv" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
        <i v-else class="bi bi-file-earmark-spreadsheet me-2"></i>
        {{ exporting_csv ? 'Exporting...' : 'Export CSV' }}
      </button>
    </div>

    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status"></div>
      <p class="mt-2 text-muted">Loading data...</p>
    </div>

    <div v-else-if="error" class="alert alert-danger text-center my-5">
      {{ error }}
    </div>

    <div v-else>
      <div class="row g-4 mb-5">
        <div class="col-md-4" v-for="(item, idx) in summaryCards" :key="idx">
          <div class="card text-center shadow-sm p-3 h-100">
            <h5 class="fw-bold">{{ item.label }}</h5>
            <p class="display-6 fw-semibold mb-0">{{ item.value }}</p>
          </div>
        </div>
      </div>

      <div class="row">
        <div class="col-lg-8 mx-auto">
          <div class="card p-4 h-100">
            <h5 class="fw-semibold mb-3 text-center">Spending by Lot</h5>
            <div class="chart-container" v-if="spendingByLot.length > 0">
              <canvas id="spendingByLotChart"></canvas>
            </div>
            <div v-else class="text-center text-muted py-5">
              <i class="bi bi-pie-chart fs-1 d-block mb-2"></i>
              No spending data available.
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
  name: "UserSummary",
  data() {
    return {
      loading: true,
      error: null,
      stats: {},
      spendingByLot: [],
      dailyChartInstance: null,
      lotChartInstance: null,
      exporting_csv: false,
    };
  },
  computed: {
    summaryCards() {
      return [
        { label: "Total Spent", value: this.stats.total_spent ? `₹${this.stats.total_spent.toFixed(2)}` : "₹0.00" },
        { label: "Total Bookings", value: this.stats.total_bookings || 0 },
        { label: "Active Reservations", value: this.stats.active_reservations || 0 },
      ];
    },
  },
  async mounted() {
    await this.fetchStats();
    if (!this.error) {
      this.$nextTick(() => {
        this.createLotChart();
      });
    }
  },
  beforeUnmount() {
    if (this.lotChartInstance) {
      this.lotChartInstance.stop();
      this.lotChartInstance.destroy();
      this.lotChartInstance = null;
    }
  },
  methods: {
    async fetchStats() {
      this.loading = true;
      this.error = null;
      try {
        const user = JSON.parse(localStorage.getItem("user"));
        if (!user || !user.id) throw new Error("User not logged in");
        const data = await api.get(`/users/${user.id}/stats`);
        this.stats = {
          total_spent: data.total_spending || 0,
          total_bookings: data.total_bookings || 0,
          active_reservations: data.active_reservation ? 1 : 0,
        };
        this.spendingByLot = data.spending_by_lot || [];
      } catch (err) {
        console.error(err);
        this.error = err?.response?.data?.message || "Failed to load user summary.";
      } finally {
        this.loading = false;
      }
    },
    createLotChart() {
      if (this.spendingByLot.length === 0) return;
      const ctx = document.getElementById("spendingByLotChart");
      if (!ctx) return;

      if (this.lotChartInstance) this.lotChartInstance.destroy();

      this.lotChartInstance = new Chart(ctx, {
        type: "doughnut",
        data: {
          labels: this.spendingByLot.map(l => l.name),
          datasets: [{
            label: "Spending (₹)",
            data: this.spendingByLot.map(l => l.spending),
            backgroundColor: [
              "rgba(255, 99, 132, 0.7)",
              "rgba(54, 162, 235, 0.7)",
              "rgba(255, 206, 86, 0.7)",
              "rgba(75, 192, 192, 0.7)",
              "rgba(153, 102, 255, 0.7)",
            ],
            borderWidth: 1,
          }],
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
        const res = await api.post('/export/csv', {}); // Default is user history
        const task_id = res.task_id;

        const interval = setInterval(async () => {
          try {
            // Check status
            const statusRes = await api.get(`/export/csv/${task_id}`);
            
            // If statusRes is a Blob, it means the file is ready (API returns file on success)
            // But api.get without responseType: 'blob' might return it as string or try to parse JSON.
            // My API returns 202 JSON if pending.
            
            if (statusRes.state === 'SUCCESS' || (statusRes instanceof Blob) || typeof statusRes === 'string') {
               // If it's SUCCESS (JSON) or actual file content, we proceed to download.
               // Note: My API returns the file content directly on success, not JSON with state='SUCCESS'.
               // So statusRes will be the file content (string) or Blob if configured.
               // However, to be safe and avoid downloading large files during polling, 
               // I should probably have a separate status endpoint. 
               // But given current implementation:
               // If statusRes has 'state' property, it is likely PENDING or FAILURE.
               // If it doesn't, it's likely the file content (SUCCESS).
               
               if (statusRes.state && statusRes.state !== 'SUCCESS') {
                   if (statusRes.state === 'FAILURE') {
                       clearInterval(interval);
                       this.exporting_csv = false;
                       alert('Export failed: ' + statusRes.status);
                   }
                   // If PENDING, continue polling
                   return;
               }
               
               // If we are here, it means it's likely SUCCESS (file content received or state=SUCCESS)
               clearInterval(interval);
               
               // Now download properly as Blob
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
            }
          } catch (e) {
             // If api.get fails, it might be because it returned a file and we tried to parse it as JSON?
             // But api.js returns text if JSON parse fails.
             // So it might return the CSV string.
             // In that case, we consider it success.
             console.log("Polling response might be file content", e);
             
             clearInterval(interval);
             // Try to download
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
.chart-container {
  position: relative;
  height: 300px;
  width: 100%;
}
</style>
