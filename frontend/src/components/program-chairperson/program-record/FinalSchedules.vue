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
          v-for="tab in tabs"
          :key="tab.value"
          @click="activeTab = tab.value"
          :class="[
            'px-4 py-2 rounded-t-lg font-normal text-sm',
            activeTab === tab.value
              ? 'bg-defaultGreen text-white  font-semibold border border-gray-300 border-b-white shadow-sm  '
              : 'bg-gray-200 text-gray-600 hover:bg-gray-300 ',
          ]"
        >
          {{ tab.label }}
        </button>
      </div>
      <!-- <div class="text-[13px] text-gray-700 px-6 flex justify-end">
        Pages / Generated Schedules
        <span class="text-gray-400 mx-1">/</span>
        <span class="font-semibold text-defaultGreen">{{ activeTab }}</span>
      </div> -->
    </div>

    <!-- Content Card -->
    <div class="bg-white shadow-sm mt-2">
      <tableFinalGenerated v-if="activeTab === 'Undergraduate Scheduled'" />
      <tableUnscheduledMeetings v-if="activeTab === 'Unscheduled Classes'" />
      <tableGraduateScheduled v-if="activeTab === 'Graduate Scheduled'" />
      <tableScheduleByRoom v-if="activeTab === 'Scheduled by Rooms'" />
    </div>
  </div>
</template>

<script>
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
      tabs: [
        { label: "Undergraduate Scheduled", value: "Undergraduate Scheduled" },
        { label: "Unscheduled Classes", value: "Unscheduled Classes" },
        { label: "Graduate Scheduled", value: "Graduate Scheduled" },
        { label: "Scheduled by Rooms", value: "Scheduled by Rooms" },
      ],
    };
  },
};
</script>

<style scoped>
/* Clean professional style */
</style>
