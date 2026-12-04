<template>
  <div class="p-2">
    <!-- Header -->
    <div class="flex justify-between items-center">
      <h1 class="font-semibold tracking-wide text-sm px-1">
        Faculty Load Generations
      </h1>
    </div>

    <!-- Tab Navigation -->
    <div class="mt-2 overflow-hidden">
      <Transition name="tabs-slide" mode="out-in">
        <!-- MAIN FOLDERS -->
        <div
          v-if="!isInsideGroup"
          key="main-folders"
          class="flex items-center gap-1"
        >
          <button
            v-for="group in tabGroups"
            :key="group.value"
            @click="selectGroup(group.value)"
            :class="[
              'px-4 py-2 rounded-t-lg text-sm transition-colors duration-200',
              activeGroup === group.value
                ? 'bg-defaultGreen text-white font-semibold border border-gray-300 border-b-white shadow-sm'
                : 'bg-gray-200 text-gray-600 hover:bg-gray-300',
            ]"
          >
            {{ group.label }}
          </button>
        </div>

        <!-- GROUP SUB TABS -->
        <div v-else key="group-tabs" class="flex items-center gap-1">
          <button
            @click="goBack"
            class="px-4 py-2 rounded-t-lg text-sm text-white bg-blue-600 hover:bg-blue-700 transition-colors duration-200 inline-flex items-center gap-1"
          >
            <icon name="arrow-left" size="xs" />
            Back
          </button>

          <button
            v-for="tab in currentTabs"
            :key="tab.value"
            @click="activeTab = tab.value"
            :class="[
              'px-4 py-2 rounded-t-lg text-sm transition-colors duration-200',
              activeTab === tab.value
                ? 'bg-defaultGreen text-white font-semibold border border-gray-300 border-b-white shadow-sm'
                : 'bg-gray-200 text-gray-600 hover:bg-gray-300',
            ]"
          >
            {{ tab.label }}
          </button>
        </div>
      </Transition>
    </div>

    <!-- Content Card -->
    <div class="bg-white">
      <Transition name="notice-fade" mode="out-in">
        <!-- PLEASE SELECT NOTICE -->
        <div
          v-if="!isInsideGroup"
          key="select-notice"
          class="flex flex-col items-center py-14 px-4 text-center border-2 border-dashed border-defaultGreen/20 min-h-screen rounded-xl mt-2"
        >
          <div
            class="flex items-center justify-center w-14 h-14 rounded-2xl bg-green-50 mb-4 mt-24"
          >
            <icon name="book-open" size="2xl" class="text-defaultGreen" />
          </div>

          <h3 class="text-sm font-semibold text-gray-700">
            Please Select a Folder
          </h3>

          <p class="text-xs text-gray-400 mt-1 max-w-sm leading-relaxed">
            Select Undergraduate, Graduate, or Special Programs above to view
            the corresponding faculty loading records and scheduling
            information.
          </p>

          <div
            class="flex items-center gap-2 mt-4 px-3 py-2 rounded-lg bg-green-50 text-defaultGreen"
          >
            <span class="text-xs font-medium">
              Select a folder above to continue
            </span>
          </div>
        </div>

        <!-- SELECTED GROUP CONTENT -->
        <div v-else key="selected-content">
          <!-- UNDERGRADUATE -->
          <template v-if="activeGroup === 'undergraduate'">
            <tableFacultyLoading
              v-if="activeTab === 'undergraduate-scheduled'"
            />

            <tableUnscheduledMeetings
              v-else-if="activeTab === 'undergraduate-unscheduled'"
            />

            <tableScheduledByRoom
              v-else-if="activeTab === 'undergraduate-rooms'"
            />

            <tableAvailableRooms
              v-else-if="activeTab === 'undergraduate-room-status'"
            />

            <tableTestSearch v-else-if="activeTab === 'undergraduate-search'" />
          </template>
          <!-- GRADUATE -->
          <template v-else-if="activeGroup === 'graduate'">
            <tableGraduateScheduled v-if="activeTab === 'graduate-scheduled'" />

            <tableGraduateUnscheduledSpecial
              v-else-if="activeTab === 'graduate-unscheduled'"
              :institute-id="iadsInstituteId"
              filter-mode="iads"
            />
          </template>

          <!-- SPECIAL PROGRAMS (SPA) -->
          <template v-else-if="activeGroup === 'spa'">
            <tableGraduateUnscheduledSpecial
              v-if="activeTab === 'spa-unscheduled'"
              :institute-id="null"
              filter-mode="non-iads"
            />
            <tableGraduateScheduledDNLI
              v-else-if="activeTab === 'spa-scheduled'"
            />
            <!-- Add SPA scheduled component here when available -->
          </template>
        </div>
      </Transition>
    </div>
  </div>
</template>

<script>
import tableFacultyLoading from "./tables/table-faculty-loading.vue";
import icon from "@/assets/icon.vue";

import tableUnscheduledMeetings from "@/components/program-chairperson/program-record/tables/table-unscheduled-meetings.vue";
import tableScheduledByRoom from "./tables/table-schedule-by-room.vue";
import tableAvailableRooms from "./tables/table-available-rooms.vue";
import tableTestSearch from "./tables/table-test-search.vue";
import tableGraduateScheduled from "@/components/admin/records/tables/table-graduate-scheduled.vue";
import tableGraduateScheduledDNLI from "@/components/admin/records/tables/table-graduate-scheduled-dnli.vue";

import tableGraduateUnscheduledSpecial from "@/components/program-chairperson/program-record/tables/table-unscheduled-meetings-special_iads.vue";

import { useFetchDataStore } from "@/store/fetch-data-store.js";

export default {
  name: "FacultyLoadingPage",

  components: {
    tableFacultyLoading,
    tableUnscheduledMeetings,
    tableScheduledByRoom,
    tableAvailableRooms,
    tableTestSearch,
    tableGraduateScheduled,
    tableGraduateUnscheduledSpecial,
    tableGraduateScheduledDNLI,

    icon,
  },

  data() {
    return {
      fetchDataStore: useFetchDataStore(),

      activeGroup: "undergraduate",
      activeTab: null,
      isInsideGroup: false,

      tabGroups: [
        { label: "Undergraduate", value: "undergraduate" },
        { label: "Graduate", value: "graduate" },
        { label: "Special Programs", value: "spa" },
      ],

      tabs: {
        undergraduate: [
          { label: "Scheduled", value: "undergraduate-scheduled" },
          { label: "Unscheduled", value: "undergraduate-unscheduled" },
          { label: "Scheduled by Rooms", value: "undergraduate-rooms" },
          { label: "Room Status", value: "undergraduate-room-status" },
          { label: "Table Search", value: "undergraduate-search" },
        ],

        graduate: [
          { label: "Scheduled", value: "graduate-scheduled" },
          { label: "Unscheduled", value: "graduate-unscheduled" },
        ],

        spa: [
          { label: "Scheduled", value: "spa-scheduled" },
          { label: "Unscheduled", value: "spa-unscheduled" },
        ],
      },
    };
  },

  computed: {
    currentTabs() {
      return this.tabs[this.activeGroup] || [];
    },

    programs() {
      return this.fetchDataStore.programs || [];
    },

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
  },

  async created() {
    if (!this.fetchDataStore.programs?.length) {
      await this.fetchDataStore.fetchPrograms();
    }

    console.log("IADS Institute ID:", this.iadsInstituteId);
  },

  methods: {
    selectGroup(group) {
      this.activeGroup = group;
      this.activeTab = this.tabs[group]?.[0]?.value ?? null;
      this.isInsideGroup = true;
    },

    goBack() {
      this.isInsideGroup = false;
      this.activeTab = null;
    },
  },
};
</script>

<style scoped>
.tabs-slide-enter-active,
.tabs-slide-leave-active {
  transition: all 0.2s ease;
}

.tabs-slide-enter-from {
  opacity: 0;
  transform: translateX(12px);
}

.tabs-slide-leave-to {
  opacity: 0;
  transform: translateX(-12px);
}

.notice-fade-enter-active,
.notice-fade-leave-active {
  transition: all 0.25s ease;
}

.notice-fade-enter-from,
.notice-fade-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
