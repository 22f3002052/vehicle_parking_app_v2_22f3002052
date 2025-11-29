import { createRouter, createWebHistory } from "vue-router";
import HomePage from "@/pages/HomePage.vue";
import LoginPage from "@/pages/LoginPage.vue";
import SignupPage from "@/pages/SignupPage.vue";
import UserDashboard from "@/pages/user/UserDashboard.vue";
import UserBookings from "@/pages/user/UserBookings.vue";
import UserSummary from "@/pages/user/UserSummary.vue";
import BookingPage from "@/pages/user/BookingPage.vue";
import UserReportsPage from "@/pages/user/UserReportsPage.vue";
import AdminDashboard from "@/pages/admin/AdminDashboard.vue";
import ViewSpots from "@/pages/admin/ViewSpots.vue";
import AddLot from "@/pages/admin/AddLot.vue";
import EditLot from "@/pages/admin/EditLot.vue";
import ViewUsers from "@/pages/admin/ViewUsers.vue";
import ViewReservations from "@/pages/admin/ViewReservations.vue";
import AdminSummary from "@/pages/admin/AdminSummary.vue";
import EditProfile from "@/pages/EditProfile.vue";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: "/", component: HomePage },
    { path: "/login", component: LoginPage },
    { path: "/signup", component: SignupPage },
    { path: "/user/dashboard", component: UserDashboard },
    { path: "/user/bookings", component: UserBookings },
    { path: "/user/summary", component: UserSummary },
    { path: "/user/book/:id", component: BookingPage },
    { path: "/user/reports", component: UserReportsPage },
    { path: "/admin/dashboard", component: AdminDashboard },
    { path: "/admin/lots/:id/spots", component: ViewSpots },
    { path: "/admin/add_lot", component: AddLot },
    { path: "/admin/update_lot/:id", component: EditLot },
    { path: "/admin/users", component: ViewUsers },
    { path: "/admin/reservations", component: ViewReservations },
    { path: "/admin/summary", component: AdminSummary },
    { path: "/profile", component: EditProfile },
  ],
});

export default router;
