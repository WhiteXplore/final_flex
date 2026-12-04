<template>
  <div class="p-2">
    <!-- Header -->
    <div class="flex justify-between items-center">
      <h1 class="font-semibold tracking-wide text-sm px-1">
        Generated Schedules
      </h1>
    </div>

    <!-- Tabs -->
    <div class="mt-2 flex justify-between items-center">
      <div class="flex gap-1 flex-wrap">
        <button
          v-for="tab in filteredTabs"
          :key="tab.value"
          @click="activeTab = tab.value"
          :class="[
            'px-4 py-2 rounded-t-lg font-normal text-sm transition-all',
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
      <!-- UNDERGRADUATE SCHEDULED -->
      <tableFinalGenerated v-if="activeTab === 'Undergraduate Scheduled'" />

      <!-- UNDERGRADUATE UNSCHEDULED -->
      <tableUnscheduledMeetings
        v-else-if="activeTab === 'Unscheduled Classes'"
      />

      <!-- GRADUATE SCHEDULED: IADS ONLY -->
      <tableGraduateScheduled
        v-else-if="isIADSInstitute && activeTab === 'Graduate Scheduled'"
      />

      <!-- GRADUATE UNSCHEDULED: IADS ONLY -->
      <tableGraduateUnscheduledSpecial
        v-else-if="isIADSInstitute && activeTab === 'Graduate Unscheduled'"
        :institute-id="iadsInstituteId"
        filter-mode="iads"
      />

      <!-- SCHEDULED BY ROOMS -->
      <tableScheduleByRoom v-else-if="activeTab === 'Scheduled by Rooms'" />
    </div>
  </div>
</template>

<script>
import axios from "axios";
import { useFetchDataStore } from "@/store/fetch-data-store";

import tableFinalGenerated from "./tables/table-final-generated.vue";
import tableUnscheduledMeetings from "./tables/table-unscheduled-meetings.vue";
import tableScheduleByRoom from "@/components/admin/records/tables/table-schedule-by-room.vue";

import tableGraduateScheduled from "@/components/admin/records/tables/table-graduate-scheduled.vue";

import tableGraduateUnscheduledSpecial from "@/components/program-chairperson/program-record/tables/table-unscheduled-meetings-special_iads.vue";

export default {
  name: "FacultyLoadingPage",

  components: {
    tableFinalGenerated,
    tableUnscheduledMeetings,
    tableScheduleByRoom,
    tableGraduateScheduled,
    tableGraduateUnscheduledSpecial,
  },

  data() {
    return {
      fetchDataStore: useFetchDataStore(),

      activeTab: "Undergraduate Scheduled",

      user: {},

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
          label: "Graduate Unscheduled",
          value: "Graduate Unscheduled",
        },
        {
          label: "Scheduled by Rooms",
          value: "Scheduled by Rooms",
        },
      ],
    };
  },

  computed: {
    // Institutes from Pinia
    institutes() {
      return this.fetchDataStore.institutes || [];
    },

    // Identify IADS institute ID
    iadsInstituteId() {
      const programs = this.fetchDataStore.programs || [];

      const iadsProgram = programs.find((program) => {
        const instituteCode = String(
          program.institute?.institute_code ?? program.institute_code ?? "",
        )
          .trim()
          .toUpperCase();

        return instituteCode === "IADS";
      });

      return (
        iadsProgram?.institute_id ??
        iadsProgram?.institute?.institute_id ??
        iadsProgram?.institute?.id ??
        null
      );
    },

    // Check logged-in user's institute
    isIADSInstitute() {
      if (!this.user?.institute_id) {
        return false;
      }

      const userInstituteId = Number(this.user.institute_id);

      const userInstitute = this.institutes.find(
        (institute) => Number(institute.institute_id) === userInstituteId,
      );

      if (!userInstitute) {
        return false;
      }

      return (
        String(userInstitute.institute_code || "")
          .trim()
          .toUpperCase() === "IADS"
      );
    },

    // Filter tabs based on institute
    filteredTabs() {
      if (this.isIADSInstitute) {
        return this.tabs.filter((tab) =>
          ["Graduate Scheduled", "Graduate Unscheduled"].includes(tab.value),
        );
      }

      return this.tabs.filter(
        (tab) =>
          !["Graduate Scheduled", "Graduate Unscheduled"].includes(tab.value),
      );
    },
  },

  async mounted() {
    await this.initializeData();
  },

  methods: {
    async initializeData() {
      await Promise.all([this.fetchInstitutes(), this.fetchUser()]);

      // Set default tab after fetching user information
      if (this.isIADSInstitute) {
        this.activeTab = "Graduate Scheduled";
      } else {
        this.activeTab = "Undergraduate Scheduled";
      }

      console.log("Logged-in user:", this.user);
      console.log("User institute ID:", this.user.institute_id);
      console.log("IADS Institute ID:", this.iadsInstituteId);
      console.log("Is IADS:", this.isIADSInstitute);
      console.log("Available tabs:", this.filteredTabs);
    },

    // Fetch institutes using Pinia
    async fetchInstitutes() {
      try {
        await this.fetchDataStore.fetchInstitutes();
      } catch (err) {
        console.error("Failed to fetch institutes:", err);
      }
    },

    // Fetch logged-in user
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

<style scoped></style>
