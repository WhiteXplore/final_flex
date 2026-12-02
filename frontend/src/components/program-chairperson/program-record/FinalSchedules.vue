<template>
  <div class="p-2">
    <!-- Header -->
    <div class="flex justify-between items-center">
      <h1 class="font-semibold tracking-wide text-sm px-1">
        Generated Schedules
      </h1>
    </div>

    <!-- Tabs -->
    <div class="mt-2 justify-between flex items-center">
      <div class="flex gap-1">
        <button
          v-for="tab in filteredTabs"
          :key="tab.value"
          @click="activeTab = tab.value"
          :class="[
            'px-4 py-2 rounded-t-lg font-normal text-sm',
            activeTab === tab.value
              ? 'bg-defaultGreen text-white font-semibold border border-gray-300 border-b-white shadow-sm'
              : 'bg-gray-200 text-gray-600 hover:bg-gray-300',
          ]"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <!-- Content Card -->
    <div class="bg-white shadow-sm mt-2">
      <!-- Undergraduate Scheduled -->
      <tableFinalGenerated v-if="activeTab === 'Undergraduate Scheduled'" />

      <!-- Unscheduled Classes -->
      <tableUnscheduledMeetings v-if="activeTab === 'Unscheduled Classes'" />

      <!-- Graduate Scheduled: IADS ONLY -->
      <tableGraduateScheduled
        v-if="isIADSInstitute && activeTab === 'Graduate Scheduled'"
      />

      <!-- Scheduled by Rooms -->
      <tableScheduleByRoom v-if="activeTab === 'Scheduled by Rooms'" />
    </div>
  </div>
</template>

<script>
import axios from "axios";

import tableFinalGenerated from "./tables/table-final-generated.vue";
import tableUnscheduledMeetings from "./tables/table-unscheduled-meetings.vue";
import tableScheduleByRoom from "@/components/admin/records/tables/table-schedule-by-room.vue";
import tableGraduateScheduled from "@/components/admin/records/tables/table-graduate-scheduled.vue";

export default {
  name: "FacultyLoadingPage",

  components: {
    tableFinalGenerated,
    tableUnscheduledMeetings,
    tableScheduleByRoom,
    tableGraduateScheduled,
  },

  data() {
    return {
      activeTab: "Undergraduate Scheduled",

      // Logged-in user
      user: {},

      // Institutes from database
      institutes: [],

      // Original tabs
      tabs: [
        {
          label: "Undergraduate Scheduled",
          value: "Undergraduate Scheduled",
        },
        {
          label: "Unscheduled Classes",
          value: "Unscheduled Classes",
        },
        {
          label: "Graduate Scheduled",
          value: "Graduate Scheduled",
        },
        {
          label: "Scheduled by Rooms",
          value: "Scheduled by Rooms",
        },
      ],
    };
  },

  computed: {
    // Check if logged-in user belongs to IADS
    isIADSInstitute() {
      if (!this.user || !this.institutes.length) {
        return false;
      }

      // Find IADS institute
      const iadsInstitute = this.institutes.find(
        (institute) =>
          String(institute.institute_code || "")
            .trim()
            .toUpperCase() === "IADS",
      );

      if (!iadsInstitute) {
        return false;
      }

      // Support both flat and nested user responses
      const userInstituteId =
        this.user.institute_id ??
        this.user.institute?.institute_id ??
        this.user.program?.institute_id ??
        this.user.program?.institute?.institute_id;

      // Compare institute IDs
      return Number(userInstituteId) === Number(iadsInstitute.institute_id);
    },

    // Display Graduate Scheduled only for IADS
    filteredTabs() {
      return this.tabs.filter((tab) => {
        if (tab.value === "Graduate Scheduled") {
          return this.isIADSInstitute;
        }

        return true;
      });
    },
  },

  async mounted() {
    await this.initializeData();
  },

  methods: {
    // Initialize user and institute data
    async initializeData() {
      await Promise.all([this.fetchInstitutes(), this.fetchUser()]);

      // Prevent non-IADS users from accessing Graduate Scheduled
      if (!this.isIADSInstitute && this.activeTab === "Graduate Scheduled") {
        this.activeTab = "Undergraduate Scheduled";
      }
    },

    // Fetch Institutes
    async fetchInstitutes() {
      try {
        const { data } = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/institute/get-institutes",
        );

        this.institutes = Array.isArray(data) ? data : [];
      } catch (err) {
        console.error("Failed to fetch institutes:", err);
        this.institutes = [];
      }
    },

    // Fetch Logged-in User
    async fetchUser() {
      try {
        const { data } = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/auth/me",
          {
            withCredentials: true,
          },
        );

        this.user = data || {};
      } catch (err) {
        console.error("Failed to fetch logged-in user:", err);
        this.user = {};
      }
    },
  },
};
</script>

<style scoped>
/* Clean professional style */
</style>
