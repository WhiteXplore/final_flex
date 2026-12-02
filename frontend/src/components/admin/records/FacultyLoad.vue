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
          <!-- Back Button -->
          <button
            @click="goBack"
            class="px-4 py-2 rounded-t-lg text-sm bg-gray-200 text-gray-600 hover:bg-gray-300 transition-colors duration-200 inline-flex items-center gap-1"
          >
            <icon name="arrow-left" size="xs" />
            Back
          </button>

          <!-- Sub Tabs -->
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
      <!-- PLEASE SELECT NOTICE -->
      <Transition name="notice-fade" mode="out-in">
        <div
          v-if="!isInsideGroup"
          key="select-notice"
          class="flex flex-col items-center py-14 px-4 text-center h-screen border-2 border-dashed border-defaultGreen/20 h-screen rounded-xl mt-2"
        >
          <!-- Icon -->
          <div
            class="flex items-center justify-center w-14 h-14 rounded-2xl bg-green-50 mb-4 mt-24"
          >
            <icon name="book-open" size="2xl" class="text-defaultGreen" />
          </div>

          <!-- Message -->
          <h3 class="text-sm font-semibold text-gray-700">
            Please Select a Folder
          </h3>

          <p class="text-xs text-gray-400 mt-1 max-w-sm leading-relaxed">
            Select Undergraduate or Graduate above to view the corresponding
            faculty loading records and scheduling information.
          </p>

          <!-- Instruction -->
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
          <!-- UNDERGRADUATE CONTENT -->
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

            <!-- Add other undergraduate components here -->
          </template>

          <!-- GRADUATE CONTENT -->
          <template v-else-if="activeGroup === 'graduate'">
            <tableGraduateScheduled v-if="activeTab === 'graduate-scheduled'" />

            <tableGraduateUnscheduled
              v-else-if="activeTab === 'graduate-unscheduled'"
            />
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
// Import Graduate components when available
// import tableGraduateLoading from "./tables/table-graduate-loading.vue";
// import tableGraduateUnscheduled from "./tables/table-graduate-unscheduled.vue";

export default {
  name: "FacultyLoadingPage",

  components: {
    tableFacultyLoading,
    tableUnscheduledMeetings,
    tableScheduledByRoom,
    tableAvailableRooms,
    tableTestSearch,
    tableGraduateScheduled,
    icon,
    // Graduate components
    // tableGraduateLoading,
    // tableGraduateUnscheduled,
  },

  data() {
    return {
      // Default active group
      activeGroup: "undergraduate",

      // No sub-tab selected initially
      activeTab: null,

      // Initially show main folders
      isInsideGroup: false,

      // Main folders
      tabGroups: [
        {
          label: "Undergraduate",
          value: "undergraduate",
        },
        {
          label: "Graduate",
          value: "graduate",
        },
        {
          label: "Special Programs",
          value: "spa",
        },
      ],

      // Sub tabs per group
      tabs: {
        undergraduate: [
          {
            label: "Scheduled",
            value: "undergraduate-scheduled",
          },
          {
            label: "Unscheduled",
            value: "undergraduate-unscheduled",
          },
          {
            label: "Scheduled by Rooms",
            value: "undergraduate-rooms",
          },
          {
            label: "Room Status",
            value: "undergraduate-room-status",
          },
          {
            label: "Table Search",
            value: "undergraduate-search",
          },
        ],

        graduate: [
          {
            label: "Scheduled",
            value: "graduate-scheduled",
          },
          {
            label: "Unscheduled",
            value: "graduate-unscheduled",
          },
        ],
        spa: [
          {
            label: "Scheduled",
            value: "spa-scheduled",
          },
          {
            label: "Unscheduled",
            value: "spa-unscheduled",
          },
        ],
      },
    };
  },

  computed: {
    currentTabs() {
      return this.tabs[this.activeGroup] || [];
    },
  },

  methods: {
    // Open selected folder
    selectGroup(group) {
      this.activeGroup = group;
      this.activeTab = this.tabs[group][0].value;
      this.isInsideGroup = true;
    },

    // Return to main folders
    goBack() {
      this.isInsideGroup = false;
      this.activeTab = null;
    },
  },
};
</script>

<style scoped>
/* Tab navigation animation */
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

/* Notice animation */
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
