<template>
  <div class="w-full space-y-5">
    <!-- Page Header / Filters -->
    <div class="flex flex-col items-center justify-between gap-3 sm:flex-row">
      <div class="grid w-full grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-5">
        <!-- Semester Dropdown -->
        <div class="dropdown-container w-full">
          <div class="dropdown-wrapper">
            <div
              class="dropdown-input cursor-pointer flex items-center justify-between border-gray-200 border shadow-none rounded-xl"
              role="button"
              tabindex="0"
              :aria-expanded="showSemesterDropdown"
              @click="
                showSemesterDropdown = !showSemesterDropdown;
                showYearLevelDropdown = false;
              "
              @keydown.enter.prevent="
                showSemesterDropdown = !showSemesterDropdown;
                showYearLevelDropdown = false;
              "
              @keydown.space.prevent="
                showSemesterDropdown = !showSemesterDropdown;
                showYearLevelDropdown = false;
              "
            >
              <span :class="filters.semester !== '' ? '' : 'text-gray-400'">
                {{ selectedSemesterLabel }}
              </span>

              <svg
                class="w-4 h-4 ml-2 transition-transform duration-200"
                :class="{ 'rotate-180': showSemesterDropdown }"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  d="M19 9l-7 7-7-7"
                />
              </svg>
            </div>

            <div v-if="showSemesterDropdown" class="dropdown-menu">
              <div
                v-for="option in semesterOptions"
                :key="option.value === '' ? 'all' : option.value"
                class="dropdown-item"
                @click="selectSemester(option.value)"
              >
                {{ option.label }}
              </div>
            </div>
          </div>
        </div>

        <!-- Year Level Dropdown -->
        <div class="dropdown-container w-full">
          <div class="dropdown-wrapper">
            <div
              class="dropdown-input cursor-pointer flex items-center justify-between border-gray-200 border shadow-none rounded-xl"
              role="button"
              tabindex="0"
              :aria-expanded="showYearLevelDropdown"
              @click="
                showYearLevelDropdown = !showYearLevelDropdown;
                showSemesterDropdown = false;
              "
              @keydown.enter.prevent="
                showYearLevelDropdown = !showYearLevelDropdown;
                showSemesterDropdown = false;
              "
              @keydown.space.prevent="
                showYearLevelDropdown = !showYearLevelDropdown;
                showSemesterDropdown = false;
              "
            >
              <span :class="filters.yearLevel !== '' ? '' : 'text-gray-400'">
                {{ selectedYearLevelLabel }}
              </span>

              <svg
                class="w-4 h-4 ml-2 transition-transform duration-200"
                :class="{ 'rotate-180': showYearLevelDropdown }"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  d="M19 9l-7 7-7-7"
                />
              </svg>
            </div>

            <div v-if="showYearLevelDropdown" class="dropdown-menu">
              <div
                v-for="option in yearLevelOptions"
                :key="option.value === '' ? 'all' : option.value"
                class="dropdown-item"
                @click="selectYearLevel(option.value)"
              >
                {{ option.label }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="flex w-full shrink-0 justify-end sm:w-auto gap-2">
        <!-- Search: preserve the original search design -->
        <div class="flex items-center gap-2">
          <div class="search-wrapper">
            <input
              v-model="filters.search"
              type="text"
              placeholder="Search courses..."
              class="search-input"
            />
            <div class="search-icon">
              <svg
                class="w-4 h-4"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                viewBox="0 0 24 24"
              >
                <circle cx="11" cy="11" r="8" />
                <path d="M21 21l-4.35-4.35" />
              </svg>
            </div>
          </div>
        </div>
        <button
          type="button"
          @click="openCreateModal"
          :disabled="!currentProgramId || loading"
          class="btn-add"
        >
          <div class="btn-add-icon">
            <icon name="add-account1.1" />
          </div>
          Add Course Offering
        </button>
      </div>
    </div>

    <!-- Offerings Table -->
    <div class="overflow-hidden rounded-lg border border-gray-200 bg-white">
      <div
        class="flex flex-col gap-2 border-b border-gray-200 px-4 py-3 sm:flex-row sm:items-center sm:justify-between"
      >
        <div>
          <h2 class="text-sm font-semibold text-gray-800">
            Configured Course Offerings
          </h2>
          <p class="mt-0.5 text-xs text-gray-500">
            {{ filteredOfferings.length }} record(s) found
          </p>
        </div>

        <button
          type="button"
          @click="fetchCourses"
          :disabled="loading"
          class="inline-flex items-center gap-1 text-xs font-medium text-blue-600 transition hover:text-blue-700 disabled:opacity-50"
        >
          <icon name="refresh-cw" :class="{ 'animate-spin': loading }" />
          Refresh
        </button>
      </div>

      <div v-if="loading" class="py-12 text-center text-sm text-gray-500">
        <icon name="loader-circle" class="mx-auto animate-spin text-2xl" />
        <p class="mt-2">Loading your program courses...</p>
      </div>

      <div v-else-if="!currentProgramId" class="py-12 text-center">
        <icon name="user-x" class="mx-auto text-3xl text-gray-300" />
        <p class="mt-2 text-sm font-medium text-gray-700">
          No program assigned
        </p>
        <p class="mt-1 text-xs text-gray-500">
          Your account must have an assigned program to view course offerings.
        </p>
      </div>

      <div v-else class="w-full overflow-x-auto">
        <table class="w-full min-w-[1050px] text-left text-sm">
          <thead
            class="bg-gray-50 text-xs uppercase tracking-wide text-gray-500"
          >
            <tr>
              <th class="px-4 py-3">No.</th>
              <th class="px-4 py-3 text-center">Sequence</th>
              <th class="px-4 py-3">Course Code</th>
              <th class="px-4 py-3">Course Title</th>
              <th class="px-4 py-3 text-center">Year Level</th>
              <th class="px-4 py-3 text-center">Semester</th>
              <th class="px-4 py-3 text-center">Lecture</th>
              <th class="px-4 py-3 text-center">Laboratory</th>
              <th class="px-4 py-3 text-center">Number of Hours</th>
              <th class="px-4 py-3 text-center">Action</th>
            </tr>
          </thead>

          <tbody class="divide-y divide-gray-100">
            <tr
              v-for="(course, index) in filteredOfferings"
              :key="course.course_id"
              class="transition hover:bg-gray-50"
            >
              <td class="px-4 py-3 text-gray-500">{{ index + 1 }}</td>

              <td class="px-4 py-3 text-center">
                <span
                  class="inline-flex rounded-md bg-blue-50 px-2 py-1 text-xs font-semibold text-blue-700"
                >
                  {{ course.sequence_number }}
                </span>
              </td>

              <td class="px-4 py-3 font-semibold text-gray-800">
                {{ course.course_code }}
              </td>

              <td class="max-w-[300px] px-4 py-3 text-gray-600">
                <span class="block truncate" :title="course.course_title">
                  {{ course.course_title }}
                </span>
              </td>

              <td class="px-4 py-3 text-center text-gray-600">
                {{ getYearLevelLabel(course.course_level) }}
              </td>

              <td class="px-4 py-3 text-center text-gray-600">
                {{ getSemesterLabel(course.course_semester) }}
              </td>

              <td class="px-4 py-3 text-center text-gray-600">
                {{ Number(course.course_lec) || 0 }}
              </td>

              <td class="px-4 py-3 text-center text-gray-600">
                {{ Number(course.course_lab) || 0 }}
              </td>

              <td class="px-4 py-3 text-center font-semibold text-gray-800">
                {{ formatHours(course.number_of_hours) }}
              </td>

              <td class="px-4 py-3 text-center">
                <button
                  type="button"
                  @click="editOffering(course)"
                  class="inline-flex items-center gap-1 rounded-md px-3 py-1.5 text-xs font-medium text-blue-600 transition hover:bg-blue-50"
                >
                  <icon name="edit" />
                  Edit
                </button>
              </td>
            </tr>

            <tr v-if="filteredOfferings.length === 0">
              <td colspan="10" class="px-4 py-12 text-center">
                <icon
                  name="calendar-x"
                  class="mx-auto text-3xl text-gray-300"
                />
                <p class="mt-2 text-sm font-medium text-gray-700">
                  No configured course offerings found
                </p>
                <p class="mt-1 text-xs text-gray-500">
                  Courses appear here only when both Number of Hours and
                  Sequence have values and belong to your program.
                </p>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <!-- Course Offering Modal -->
      <CourseOfferingPlanModal
        :show="showModal"
        :is-editing="isEditing"
        :initial-data="selectedOfferings"
        @close="closeModal"
        @offerings-updated="handleOfferingsUpdated"
      />
    </div>
  </div>
</template>

<script>
import axios from "axios";
import { toast } from "vue3-toastify";
import CourseOfferingPlanModal from "../modals/add-course-scheduling-plan.vue";
import icon from "@/assets/icon.vue";

export default {
  name: "CourseOfferingPlan",

  components: {
    CourseOfferingPlanModal,
    icon,
  },

  data() {
    return {
      currentUser: null,
      allCourses: [],
      loading: false,

      showModal: false,
      isEditing: false,
      selectedOfferings: [],

      showSemesterDropdown: false,
      showYearLevelDropdown: false,

      semesterOptions: [
        { label: "All Semesters", value: "" },
        { label: "First Semester", value: 1 },
        { label: "Second Semester", value: 2 },
        { label: "Summer", value: 3 },
      ],

      filters: {
        semester: "",
        yearLevel: "",
        search: "",
      },
    };
  },

  computed: {
    currentProgramId() {
      return Number(
        this.currentUser?.program_id ??
          this.currentUser?.program?.program_id ??
          0,
      );
    },

    programCourses() {
      if (!this.currentProgramId) return [];

      return this.allCourses.filter((course) => {
        const directProgramId = course.program_id ?? course.program?.program_id;

        if (
          directProgramId !== null &&
          directProgramId !== undefined &&
          Number(directProgramId) === this.currentProgramId
        ) {
          return true;
        }

        const relations = [
          ...(Array.isArray(course.curriculumCourses)
            ? course.curriculumCourses
            : []),
          ...(Array.isArray(course.curriculum_courses)
            ? course.curriculum_courses
            : []),
        ];

        return relations.some((relation) => {
          const curriculum = relation?.curriculum || {};
          const relatedProgramId =
            curriculum.program_id ??
            curriculum.program?.program_id ??
            relation.program_id ??
            relation.program?.program_id;

          return (
            relatedProgramId !== null &&
            relatedProgramId !== undefined &&
            Number(relatedProgramId) === this.currentProgramId
          );
        });
      });
    },

    configuredOfferings() {
      return this.programCourses.filter((course) => {
        const hours = course.number_of_hours;
        const sequence = course.sequence_number;

        return (
          hours !== null &&
          hours !== undefined &&
          hours !== "" &&
          Number.isFinite(Number(hours)) &&
          Number(hours) > 0 &&
          sequence !== null &&
          sequence !== undefined &&
          sequence !== "" &&
          Number.isInteger(Number(sequence)) &&
          Number(sequence) > 0
        );
      });
    },

    yearLevelOptions() {
      const levels = [
        ...new Set(
          this.configuredOfferings
            .map((course) => Number(course.course_level))
            .filter((level) => Number.isFinite(level) && level > 0),
        ),
      ].sort((a, b) => a - b);

      return [
        { label: "All Year Levels", value: "" },
        ...levels.map((level) => ({
          label: this.getYearLevelLabel(level),
          value: String(level),
        })),
      ];
    },

    selectedSemesterLabel() {
      return (
        this.semesterOptions.find(
          (option) => option.value === this.filters.semester,
        )?.label || "Select Semester"
      );
    },

    selectedYearLevelLabel() {
      return (
        this.yearLevelOptions.find(
          (option) => option.value === this.filters.yearLevel,
        )?.label || "Select Year Level"
      );
    },

    filteredOfferings() {
      let result = [...this.configuredOfferings];

      if (this.filters.semester !== "") {
        result = result.filter(
          (course) =>
            Number(course.course_semester) === Number(this.filters.semester),
        );
      }

      if (this.filters.yearLevel !== "") {
        result = result.filter(
          (course) =>
            Number(course.course_level) === Number(this.filters.yearLevel),
        );
      }

      const keyword = this.filters.search.trim().toLowerCase();

      if (keyword) {
        result = result.filter((course) => {
          const code = String(course.course_code || "").toLowerCase();
          const title = String(course.course_title || "").toLowerCase();

          return code.includes(keyword) || title.includes(keyword);
        });
      }

      return result.sort(
        (a, b) => Number(a.sequence_number) - Number(b.sequence_number),
      );
    },
  },

  async mounted() {
    await this.initializePage();
  },

  methods: {
    getApiUrl() {
      return process.env.VUE_APP_API_BASE_URL;
    },

    async initializePage() {
      try {
        await this.fetchUser();
        await this.fetchCourses();
      } catch (error) {
        console.error("Failed to initialize course offering page:", error);

        toast.error(
          error.response?.data?.message ||
            error.message ||
            "Failed to load course offerings.",
        );
      }
    },

    async fetchUser() {
      const response = await axios.get(`${this.getApiUrl()}/auth/me`, {
        withCredentials: true,
      });

      this.currentUser =
        response.data?.user ||
        response.data?.data?.user ||
        response.data?.data ||
        response.data;

      if (!this.currentProgramId) {
        throw new Error("Your account does not have an assigned program.");
      }
    },

    async fetchCourses() {
      try {
        this.loading = true;

        const response = await axios.get(
          `${this.getApiUrl()}/courses/get-courses`,
        );

        this.allCourses = Array.isArray(response.data)
          ? response.data
          : Array.isArray(response.data?.data)
          ? response.data.data
          : [];
      } catch (error) {
        console.error(
          "Failed to fetch courses:",
          error.response?.data || error,
        );

        toast.error(
          error.response?.data?.message || "Failed to fetch courses.",
        );
      } finally {
        this.loading = false;
      }
    },

    toggleDropdown(type) {
      if (type === "semester") {
        this.showSemesterDropdown = !this.showSemesterDropdown;
        this.showYearLevelDropdown = false;
        return;
      }

      if (type === "yearLevel") {
        this.showYearLevelDropdown = !this.showYearLevelDropdown;
        this.showSemesterDropdown = false;
      }
    },

    selectSemester(value) {
      this.filters.semester = value;
      this.showSemesterDropdown = false;
    },

    selectYearLevel(value) {
      this.filters.yearLevel = value;
      this.showYearLevelDropdown = false;
    },

    getYearLevelLabel(level) {
      const labels = {
        1: "1st Year",
        2: "2nd Year",
        3: "3rd Year",
        4: "4th Year",
        5: "5th Year",
        6: "6th Year",
      };

      return labels[Number(level)] || (level ? `${level}th Year` : "N/A");
    },

    getSemesterLabel(semester) {
      const labels = {
        1: "First Semester",
        2: "Second Semester",
        3: "Summer",
      };

      return labels[Number(semester)] || "N/A";
    },

    formatHours(value) {
      const hours = Number(value);

      return Number.isFinite(hours) ? hours.toLocaleString() : "—";
    },

    openCreateModal() {
      this.isEditing = false;
      this.selectedOfferings = [];
      this.showModal = true;
    },

    editOffering(course) {
      this.isEditing = true;
      this.selectedOfferings = [{ ...course }];
      this.showModal = true;
    },

    closeModal() {
      this.showModal = false;
      this.isEditing = false;
      this.selectedOfferings = [];
    },

    async handleOfferingsUpdated() {
      await this.fetchCourses();
    },
  },
};
</script>
