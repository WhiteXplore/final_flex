<template>
  <div class="px-2 mt-2">
    <!-- Headers -->
    <div class="flex justify-between items-start">
      <h1 class="font-semibold tracking-wide text-sm px-1">
        Course Scheduling Plan
      </h1>
    </div>

    <!-- Main Content  -->
    <div class="mt-3">
      <!-- Table -->
      <tableCourseSchedulingPlan />
    </div>
  </div>
</template>

<script>
import tableCourseSchedulingPlan from "./tables/table-course-scheduling-plan.vue";
export default {
  name: "CourseSchedulingPlanPage",
  components: {
    tableCourseSchedulingPlan,
  },
};
</script>

<style scoped>
/* Add any required styles here */
</style>
