import { defineStore } from "pinia";

export const useBookingStore = defineStore("booking", {
  state: () => ({
    booking: (() => {
      try {
        const saved = localStorage.getItem("booking");
        return saved
          ? JSON.parse(saved)
          : {
              lot: null,
              spot: null,
              startTime: null,
              endTime: null,
            };
      } catch (e) {
        console.warn("Failed to parse booking from localStorage", e);
        return {
          lot: null,
          spot: null,
          startTime: null,
          endTime: null,
        };
      }
    })(),
  }),

  getters: {
    isEmpty: (state) =>
      !state.booking.lot &&
      !state.booking.spot &&
      !state.booking.startTime &&
      !state.booking.endTime,

    isComplete: (state) =>
      state.booking.lot &&
      state.booking.spot &&
      state.booking.startTime &&
      state.booking.endTime,

    summary: (state) => state.booking,
  },

  actions: {
    setLot(lot) {
      this.booking.lot = lot;
      this.saveToStorage();
    },

    setSpot(spot) {
      this.booking.spot = spot;
      this.saveToStorage();
    },

    setTimeRange(start, end) {
      this.booking.startTime = start;
      this.booking.endTime = end;
      this.saveToStorage();
    },

    removeLot() {
      this.booking.lot = null;
      this.saveToStorage();
    },

    removeSpot() {
      this.booking.spot = null;
      this.saveToStorage();
    },

    resetBooking() {
      this.booking = {
        lot: null,
        spot: null,
        startTime: null,
        endTime: null,
      };
      this.saveToStorage();
    },

    saveToStorage() {
      localStorage.setItem("booking", JSON.stringify(this.booking));
    },
  },
});
