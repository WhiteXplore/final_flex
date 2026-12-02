<template>
  <div class="px-2 mt-2">
    <!-- Headers -->
    <div class="flex justify-between items-start">
      <h1 class="font-semibold tracking-wide text-sm px-1">
        Generation Settings
      </h1>
    </div>

    <!-- Main Content  -->
    <div class="mt-3">
      <!-- Table -->
      <tableGenerationSettings />
    </div>
  </div>
</template>

<script>
import tableGenerationSettings from "./tables/table-generation-settings";
export default {
  name: "GenerationSettingsPage",
  components: {
    tableGenerationSettings,
  },
};
</script>

<style scoped>
/* Add any required styles here */
</style>
