<template>
  <div v-if="show" class="modal-overlay" @click.self="closeModal">
    <div class="w-full max-w-[1100px] min-w-0">
      <form
        ref="offeringForm"
        @submit.prevent="saveOfferings"
        class="w-full max-h-[calc(100dvh-2rem)] flex flex-col overflow-hidden bg-white text-[13px] rounded-[16px] shadow-lg"
      >
        <!-- HEADER -->
        <div class="modal-header">
          <div class="flex items-center gap-3">
            <!-- Icon -->
            <div class="glass-container">
              <icon name="circle-add2" class="text-white" />
            </div>

            <!-- Title -->
            <div>
              <h2 class="text-lg font-semibold text-white">
                {{
                  isEditing
                    ? "Edit Course Offerings"
                    : "Create Course Offerings"
                }}
              </h2>

              <p class="text-xs text-green-100">
                Manage course offerings and configure the required hours and
                sequence for each course.
              </p>
            </div>
          </div>

          <icon
            :name="'circle-close3'"
            @click="$emit('close')"
            class="close-button-header"
          />
        </div>

        <!-- BODY -->
        <div
          class="w-full flex-1 min-h-0 overflow-y-auto overscroll-contain p-4 sm:p-5"
        >
          <div class="w-full min-w-0 space-y-5">
            <!-- AVAILABLE COURSES -->
            <section class="border border-gray-200 rounded-lg overflow-hidden">
              <!-- COLLAPSIBLE SECTION HEADER -->
              <button
                type="button"
                @click="showAvailableCourses = !showAvailableCourses"
                :aria-expanded="showAvailableCourses"
                class="w-full flex items-center justify-between gap-3 p-4 text-left bg-gray-50 hover:bg-gray-100 transition"
              >
                <div class="min-w-0 flex-1">
                  <div class="flex flex-wrap items-center gap-2">
                    <h2 class="text-base font-bold text-gray-800">
                      Available Courses
                    </h2>
                    <span
                      class="px-2 py-0.5 bg-green-50 text-green-700 rounded-full text-[10px] font-semibold"
                    >
                      {{ availableCourses.length }} Available
                    </span>
                    <span
                      class="px-2 py-0.5 bg-blue-50 text-blue-700 rounded-full text-[10px] font-semibold"
                    >
                      {{ selectedCourses.length }} Selected
                    </span>
                  </div>
                  <p class="text-xs text-gray-500 mt-1">
                    Courses assigned to your program. Filter by course semester
                    and year level.
                  </p>
                </div>

                <span
                  class="shrink-0 inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md border border-gray-200 bg-white text-[11px] font-semibold text-gray-600"
                >
                  {{ showAvailableCourses ? "Hide" : "Show" }}
                  <icon
                    name="chevron-down"
                    class="text-gray-500 transition-transform duration-200"
                    :class="{ 'rotate-180': showAvailableCourses }"
                  />
                </span>
              </button>

              <div v-show="showAvailableCourses" class="p-3 sm:p-4">
                <!-- SEARCH, SEMESTER AND YEAR LEVEL FILTERS -->

                <div
                  class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-4 items-center"
                >
                  <!-- Course Semester Dropdown -->
                  <div class="dropdown-container w-full min-w-0">
                    <div class="dropdown-wrapper">
                      <div
                        class="dropdown-input cursor-pointer flex items-center justify-between border border-gray-200 shadow-none rounded-xl"
                        role="button"
                        tabindex="0"
                        :aria-expanded="showAvailableSemesterDropdown"
                        @click="
                          showAvailableSemesterDropdown =
                            !showAvailableSemesterDropdown;
                          showAvailableYearLevelDropdown = false;
                        "
                        @keydown.enter.prevent="
                          showAvailableSemesterDropdown =
                            !showAvailableSemesterDropdown;
                          showAvailableYearLevelDropdown = false;
                        "
                        @keydown.space.prevent="
                          showAvailableSemesterDropdown =
                            !showAvailableSemesterDropdown;
                          showAvailableYearLevelDropdown = false;
                        "
                      >
                        <span
                          :class="
                            availableCourseSemester !== ''
                              ? ''
                              : 'text-gray-400'
                          "
                        >
                          {{ selectedAvailableSemesterLabel }}
                        </span>

                        <svg
                          class="w-4 h-4 ml-2 shrink-0 transition-transform duration-200"
                          :class="{
                            'rotate-180': showAvailableSemesterDropdown,
                          }"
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

                      <div
                        v-if="showAvailableSemesterDropdown"
                        class="dropdown-menu"
                      >
                        <div
                          v-for="option in availableSemesterOptions"
                          :key="option.value === '' ? 'all' : option.value"
                          class="dropdown-item"
                          @click="selectAvailableSemester(option.value)"
                        >
                          {{ option.label }}
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Year Level Dropdown -->
                  <div class="dropdown-container w-full min-w-0">
                    <div class="dropdown-wrapper">
                      <div
                        class="dropdown-input cursor-pointer flex items-center justify-between border border-gray-200 shadow-none rounded-xl"
                        role="button"
                        tabindex="0"
                        :aria-expanded="showAvailableYearLevelDropdown"
                        @click="
                          showAvailableYearLevelDropdown =
                            !showAvailableYearLevelDropdown;
                          showAvailableSemesterDropdown = false;
                        "
                        @keydown.enter.prevent="
                          showAvailableYearLevelDropdown =
                            !showAvailableYearLevelDropdown;
                          showAvailableSemesterDropdown = false;
                        "
                        @keydown.space.prevent="
                          showAvailableYearLevelDropdown =
                            !showAvailableYearLevelDropdown;
                          showAvailableSemesterDropdown = false;
                        "
                      >
                        <span
                          :class="
                            availableCourseLevel !== '' ? '' : 'text-gray-400'
                          "
                        >
                          {{ selectedAvailableYearLevelLabel }}
                        </span>

                        <svg
                          class="w-4 h-4 ml-2 shrink-0 transition-transform duration-200"
                          :class="{
                            'rotate-180': showAvailableYearLevelDropdown,
                          }"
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

                      <div
                        v-if="showAvailableYearLevelDropdown"
                        class="dropdown-menu"
                      >
                        <div
                          v-for="option in availableYearLevelOptions"
                          :key="option.value === '' ? 'all' : option.value"
                          class="dropdown-item"
                          @click="selectAvailableYearLevel(option.value)"
                        >
                          {{ option.label }}
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Search Input -->
                  <div class="w-full min-w-0 flex justify-start">
                    <div class="search-wrapper">
                      <input
                        v-model="searchQuery"
                        type="text"
                        placeholder="Search courses..."
                        class="search-input w-full"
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

                  <!-- Select All Button -->
                  <div class="w-full sm:w-auto flex items-center justify-end">
                    <button
                      type="button"
                      @click="toggleSelectAll"
                      :disabled="!filteredAvailableCourses.length"
                      class="w-full sm:w-auto whitespace-nowrap border border-green-700 text-green-700 px-4 py-3 rounded-xl hover:bg-green-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {{
                        allVisibleSelected
                          ? "Deselect Visible"
                          : "Select All Visible"
                      }}
                    </button>
                  </div>
                </div>

                <!-- COURSE LIST -->
                <div
                  class="border border-gray-200 rounded-lg mt-3 overflow-hidden"
                >
                  <div
                    class="grid grid-cols-12 gap-2 bg-gray-50 px-4 py-3 text-[10px] font-semibold text-gray-500 uppercase"
                  >
                    <div class="col-span-1 text-center">Select</div>
                    <div class="col-span-2">Course Code</div>
                    <div class="col-span-5">Course Title</div>
                    <div class="col-span-1 text-center">Level</div>
                    <div class="col-span-1 text-center">Lec</div>
                    <div class="col-span-1 text-center">Lab</div>
                    <div class="col-span-1 text-center">Sem.</div>
                  </div>

                  <div
                    v-if="coursesLoading"
                    class="py-10 text-center text-gray-400"
                  >
                    <icon name="loader-circle" class="animate-spin text-2xl" />
                    <p class="mt-2">Loading program courses...</p>
                  </div>

                  <div v-else-if="!currentProgramId" class="py-10 text-center">
                    <icon
                      name="user-x"
                      class="text-3xl text-gray-300 mx-auto"
                    />
                    <p class="font-medium text-gray-600 mt-2">
                      No program assigned
                    </p>
                    <p class="text-xs text-gray-400 mt-1">
                      Your account must have an assigned program.
                    </p>
                  </div>

                  <div
                    v-else-if="!programCourses.length"
                    class="py-10 text-center"
                  >
                    <icon
                      name="book-x"
                      class="text-3xl text-gray-300 mx-auto"
                    />
                    <p class="font-medium text-gray-600 mt-2">
                      No courses found for your program
                    </p>
                    <p class="text-xs text-gray-400 mt-1">
                      Check the course curriculum relationships and program
                      assignment.
                    </p>
                  </div>

                  <div
                    v-else-if="!filteredAvailableCourses.length"
                    class="py-10 text-center"
                  >
                    <icon
                      name="book-x"
                      class="text-3xl text-gray-300 mx-auto"
                    />
                    <p class="font-medium text-gray-600 mt-2">
                      No matching courses found
                    </p>
                    <p class="text-xs text-gray-400 mt-1">
                      Try another semester or search keyword.
                    </p>
                  </div>

                  <div
                    v-else
                    class="max-h-[260px] overflow-y-auto divide-y divide-gray-100"
                  >
                    <label
                      v-for="course in filteredAvailableCourses"
                      :key="course.course_id"
                      class="grid grid-cols-12 gap-2 items-center px-4 py-3 hover:bg-green-50 cursor-pointer transition"
                      :class="{
                        'bg-green-50': isCourseSelected(course.course_id),
                      }"
                    >
                      <div class="col-span-1 flex justify-center">
                        <input
                          type="checkbox"
                          :checked="isCourseSelected(course.course_id)"
                          @change="toggleCourse(course)"
                          class="w-4 h-4 accent-green-700"
                        />
                      </div>

                      <div class="col-span-2 font-semibold text-gray-800">
                        {{ course.course_code }}
                      </div>

                      <div class="col-span-5 min-w-0">
                        <p class="text-gray-600 truncate">
                          {{ course.course_title }}
                        </p>
                        <p
                          v-if="course.course_requisite"
                          class="text-[10px] text-gray-400 truncate mt-1"
                        >
                          Requisite: {{ course.course_requisite }}
                        </p>
                      </div>

                      <div class="col-span-1 text-center">
                        {{ course.course_level ?? "—" }}
                      </div>

                      <div class="col-span-1 text-center">
                        {{ course.course_lec ?? 0 }}
                      </div>

                      <div class="col-span-1 text-center">
                        {{ course.course_lab ?? 0 }}
                      </div>

                      <div class="col-span-1 text-center">
                        {{ course.course_semester ?? "—" }}
                      </div>
                    </label>
                  </div>

                  <div
                    class="px-4 py-2 border-t bg-gray-50 text-xs text-gray-500 flex justify-between"
                  >
                    <span>
                      {{ filteredAvailableCourses.length }} courses displayed
                    </span>
                    <span>{{ selectedCourses.length }} selected</span>
                  </div>
                </div>
              </div>
            </section>

            <!-- OFFERING CONFIGURATION -->
            <section
              v-if="selectedCourses.length"
              class="border border-gray-200 rounded-lg overflow-hidden"
            >
              <!-- COLLAPSIBLE SECTION HEADER -->
              <button
                type="button"
                @click="showOfferingConfiguration = !showOfferingConfiguration"
                :aria-expanded="showOfferingConfiguration"
                class="w-full flex items-center justify-between gap-3 p-4 text-left bg-gray-50 hover:bg-gray-100 transition"
              >
                <div class="min-w-0">
                  <div class="flex items-center gap-2">
                    <h2 class="text-base font-bold text-gray-800">
                      Offering Configuration
                    </h2>
                    <span
                      class="px-2 py-0.5 bg-blue-50 text-blue-700 rounded-full text-[10px] font-semibold"
                    >
                      {{ selectedCourses.length }} Selected
                    </span>
                  </div>
                  <p class="text-xs text-gray-500 mt-1">
                    Set the required number of hours and sequence for each
                    selected course.
                  </p>
                </div>

                <span
                  class="shrink-0 inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md border border-gray-200 bg-white text-[11px] font-semibold text-gray-600"
                >
                  {{ showOfferingConfiguration ? "Hide" : "Show" }}
                  <icon
                    name="chevron-down"
                    class="text-gray-500 transition-transform duration-200"
                    :class="{ 'rotate-180': showOfferingConfiguration }"
                  />
                </span>
              </button>

              <div v-show="showOfferingConfiguration" class="p-3 sm:p-4">
                <div class="border border-gray-200 rounded-lg overflow-hidden">
                  <div
                    class="grid grid-cols-12 gap-3 px-4 py-3 bg-gray-50 text-[10px] uppercase font-semibold text-gray-500"
                  >
                    <div class="col-span-4">Course</div>
                    <div class="col-span-3">Number of Hours</div>
                    <div class="col-span-3">Sequence</div>
                    <div class="col-span-2 text-center">Action</div>
                  </div>

                  <div
                    class="max-h-[300px] overflow-y-auto divide-y divide-gray-100"
                  >
                    <div
                      v-for="item in selectedCourses"
                      :key="item.course_id"
                      class="grid grid-cols-12 gap-3 items-center px-4 py-3"
                    >
                      <div class="col-span-4 min-w-0">
                        <p class="font-semibold text-gray-800 truncate">
                          {{ item.course_code }}
                        </p>
                        <p class="text-[11px] text-gray-500 truncate">
                          {{ item.course_title }}
                        </p>
                        <span
                          v-if="item.id"
                          class="inline-flex items-center rounded-md border border-blue-200 bg-blue-50 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wide text-blue-700"
                        >
                          Existing Offering
                        </span>

                        <span
                          v-else
                          class="inline-flex items-center rounded-md border border-green-200 bg-green-50 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wide text-green-700"
                        >
                          New Offering
                        </span>
                      </div>

                      <div class="col-span-3">
                        <input
                          v-model.number="item.number_of_hours"
                          type="number"
                          min="0.5"
                          step="0.5"
                          required
                          placeholder="Enter hours"
                          class="w-full border border-gray-300 rounded-md px-2 py-2 outline-none focus:border-green-700 text-xs"
                        />
                      </div>

                      <div class="col-span-3">
                        <input
                          v-model.number="item.sequence_number"
                          type="number"
                          min="1"
                          step="1"
                          required
                          placeholder="Sequence"
                          class="w-full border border-gray-300 rounded-md px-2 py-2 outline-none focus:border-green-700 text-xs"
                        />
                      </div>

                      <div
                        class="col-span-2 flex justify-center items-center gap-1"
                      >
                        <button
                          v-if="item.id"
                          type="button"
                          @click="deleteOffering(item)"
                          :disabled="saving"
                          title="Delete existing offering"
                          class="text-white hover:text-red-800 border hover:border-red-800 bg-red-800 hover:bg-red-50 px-1.5 h-7 rounded-md disabled:opacity-50 hover:scale-105 transition"
                        >
                          <icon name="delete" />
                        </button>

                        <button
                          type="button"
                          @click="removeCourse(item.course_id)"
                          title="Remove from selection"
                          class="text-white hover:text-blue-800 border hover:border-blue-800 bg-blue-800 hover:bg-blue-50 px-1.5 h-7 rounded-md hover:scale-105 transition"
                        >
                          <icon name="circle-arrow-left" />
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </section>

            <div
              v-else
              class="border border-dashed border-gray-300 rounded-lg py-8 text-center"
            >
              <icon name="list-checks" class="text-3xl text-gray-300 mx-auto" />
              <p class="font-medium text-gray-600 mt-2">
                No courses selected yet
              </p>
              <p class="text-xs text-gray-400 mt-1">
                Select courses above to configure their offerings.
              </p>
            </div>

            <!-- FOOTER -->
            <div class="w-full h-[1px] bg-gray-200"></div>

            <div
              class="sticky bottom-0 z-10 -mx-1 bg-white/95 py-3 flex flex-col sm:flex-row justify-between items-center gap-3"
            >
              <p class="text-xs text-gray-500">
                {{ selectedCourses.length }} course(s) configured
              </p>

              <div class="flex justify-end gap-2">
                <button
                  type="button"
                  class="btn-cancel"
                  @click="closeModal"
                  :disabled="saving"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  :disabled="
                    saving ||
                    coursesLoading ||
                    !selectedCourses.length ||
                    !currentProgramId
                  "
                  class="btn-save"
                >
                  {{ saving ? "Saving..." : "Save Offerings" }}
                  ({{ selectedCourses.length }})
                </button>
              </div>
            </div>
          </div>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import axios from "axios";
import icon from "@/assets/icon.vue";
import { toast } from "vue3-toastify";
import { useFetchDataStore } from "../../../../store/fetch-data-store";

export default {
  name: "CourseOfferingPlanModal",

  components: {
    icon,
  },

  props: {
    show: {
      type: Boolean,
      default: false,
    },

    isEditing: {
      type: Boolean,
      default: false,
    },

    initialData: {
      type: Array,
      default: () => [],
    },
  },

  emits: ["close", "offerings-updated"],

  data() {
    return {
      fetchDataStore: null,
      currentUserData: null,

      availableCourseSemester: "",
      availableCourseLevel: "",
      showAvailableSemesterDropdown: false,
      showAvailableYearLevelDropdown: false,

      coursesLoading: false,
      offeringsLoading: false,
      saving: false,

      searchQuery: "",

      selectedCourses: [],
      offerings: [],
      showOfferingConfiguration: false,
      showAvailableCourses: true,

      initialized: false,
    };
  },

  computed: {
    currentUser() {
      return this.currentUserData || this.fetchDataStore?.user || null;
    },

    currentProgramId() {
      return (
        this.currentUser?.program_id ??
        this.currentUser?.program?.program_id ??
        null
      );
    },

    programName() {
      return (
        this.currentUser?.program?.program_name ||
        this.currentUser?.program_name ||
        "Assigned Program"
      );
    },

    courses() {
      const data = this.fetchDataStore?.courses;

      if (Array.isArray(data)) {
        return data;
      }

      if (Array.isArray(data?.data)) {
        return data.data;
      }

      return [];
    },

    /*
     * Supports:
     * course.curriculumCourses[]
     * course.curriculum_courses[]
     * course.program_id
     * course.program.program_id
     *
     * Expected curriculum relationship:
     * curriculumCourses[].curriculum.program_id
     */
    programCourses() {
      if (!this.currentProgramId) return [];

      const programId = Number(this.currentProgramId);

      return this.courses.filter((course) => {
        const directProgramId = course.program_id ?? course.program?.program_id;

        if (
          directProgramId !== null &&
          directProgramId !== undefined &&
          Number(directProgramId) === programId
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
            Number(relatedProgramId) === programId
          );
        });
      });
    },

    /*
     * Return the distinct year levels available in this program.
     * Sorting numerically keeps 1st Year, 2nd Year, 3rd Year, etc. in order.
     */
    availableCourseLevels() {
      return [
        ...new Set(
          this.programCourses
            .map((course) => Number(course.course_level))
            .filter((level) => Number.isFinite(level) && level > 0),
        ),
      ].sort((a, b) => a - b);
    },

    availableSemesterOptions() {
      return [
        { label: "All Course Semesters", value: "" },
        { label: "First Semester", value: "1" },
        { label: "Second Semester", value: "2" },
      ];
    },

    availableYearLevelOptions() {
      return [
        { label: "All Year Levels", value: "" },
        ...this.availableCourseLevels.map((level) => ({
          label: this.getYearLevelLabel(level),
          value: String(level),
        })),
      ];
    },

    selectedAvailableSemesterLabel() {
      return (
        this.availableSemesterOptions.find(
          (option) => option.value === this.availableCourseSemester,
        )?.label || "All Course Semesters"
      );
    },

    selectedAvailableYearLevelLabel() {
      return (
        this.availableYearLevelOptions.find(
          (option) => option.value === this.availableCourseLevel,
        )?.label || "All Year Levels"
      );
    },

    /*
     * Available-course filters. Empty values mean all course semesters
     * or all year levels.
     */
    availableCourses() {
      let result = [...this.programCourses];

      if (this.availableCourseSemester !== "") {
        result = result.filter(
          (course) =>
            Number(course.course_semester) ===
            Number(this.availableCourseSemester),
        );
      }

      if (this.availableCourseLevel !== "") {
        result = result.filter(
          (course) =>
            Number(course.course_level) === Number(this.availableCourseLevel),
        );
      }

      return result;
    },

    filteredAvailableCourses() {
      const query = this.searchQuery.trim().toLowerCase();

      if (!query) {
        return this.availableCourses;
      }

      return this.availableCourses.filter((course) => {
        const searchable = [
          course.course_code,
          course.course_title,
          course.course_requisite,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();

        return searchable.includes(query);
      });
    },

    allVisibleSelected() {
      if (!this.filteredAvailableCourses.length) return false;

      return this.filteredAvailableCourses.every((course) =>
        this.isCourseSelected(course.course_id),
      );
    },
  },

  watch: {
    show: {
      immediate: true,
      async handler(value) {
        if (value) {
          await this.initializeModal();
        }
      },
    },

    initialData: {
      deep: true,
      handler() {
        if (this.show && this.initialized) {
          this.initializeSelectedCourses();
        }
      },
    },
  },

  created() {
    this.fetchDataStore = useFetchDataStore();
  },

  methods: {
    selectAvailableSemester(value) {
      this.availableCourseSemester = value;
      this.showAvailableSemesterDropdown = false;
    },

    selectAvailableYearLevel(value) {
      this.availableCourseLevel = value;
      this.showAvailableYearLevelDropdown = false;
    },

    getYearLevelLabel(level) {
      const suffixes = {
        1: "1st Year",
        2: "2nd Year",
        3: "3rd Year",
        4: "4th Year",
        5: "5th Year",
        6: "6th Year",
      };

      return suffixes[Number(level)] || `${level}th Year`;
    },

    getApiUrl() {
      return process.env.VUE_APP_API_BASE_URL;
    },

    getOfferingId(offering) {
      return (
        offering.id ??
        offering.course_offering_plan_id ??
        offering.offering_id ??
        null
      );
    },

    getOfferingCourseId(offering) {
      return Number(
        offering.course_id ?? offering.course?.course_id ?? offering.course?.id,
      );
    },

    async initializeModal() {
      this.initialized = false;

      this.searchQuery = "";
      this.availableCourseSemester = "";
      this.availableCourseLevel = "";
      this.showAvailableSemesterDropdown = false;
      this.showAvailableYearLevelDropdown = false;
      this.selectedCourses = [];
      this.showOfferingConfiguration = false;
      this.showAvailableCourses = true;
      this.currentUserData = null;

      try {
        // Fetch authenticated user and courses together.
        await Promise.all([this.fetchUser(), this.fetchCourses()]);

        if (!this.currentProgramId) {
          toast.warning("Your account does not have an assigned program.");
          return;
        }

        // Load existing offerings after obtaining program_id.
        await this.loadOfferings();

        this.initializeSelectedCourses();

        this.initialized = true;

        console.log("Modal initialized successfully.");
        console.log("Program:", this.programName);
        console.log("Available courses:", this.programCourses);
      } catch (error) {
        console.error("Failed to initialize offering modal:", error);

        toast.error(
          error.response?.data?.message ||
            error.message ||
            "Failed to load course offering information.",
        );
      }
    },

    async fetchUser() {
      try {
        const response = await axios.get(`${this.getApiUrl()}/auth/me`, {
          withCredentials: true,
        });

        // Support both { user: {...} } and direct user responses.
        this.currentUserData =
          response.data?.user ||
          response.data?.data?.user ||
          response.data?.data ||
          response.data;

        if (
          !this.currentUserData?.program_id &&
          !this.currentUserData?.program?.program_id
        ) {
          console.error(
            "Current user has no assigned program:",
            this.currentUserData,
          );

          throw new Error("Your account does not have an assigned program.");
        }

        console.log("Authenticated user:", this.currentUserData);
        console.log("Current program ID:", this.currentProgramId);

        return this.currentUserData;
      } catch (error) {
        console.error("Failed to fetch current user:", error);
        throw error;
      }
    },
    async fetchCourses() {
      this.coursesLoading = true;

      try {
        await this.fetchDataStore.fetchCourses();

        console.log("Fetched courses:", this.courses);
        console.log("Current user:", this.currentUser);
        console.log("Current program ID:", this.currentProgramId);
        console.log("Matched program courses:", this.programCourses);
      } catch (error) {
        console.error("Failed to fetch courses:", error);
        throw error;
      } finally {
        this.coursesLoading = false;
      }
    },

    async loadOfferings() {
      try {
        const response = await axios.get(
          `${this.getApiUrl()}/courses/get-courses`,
        );

        const courses = Array.isArray(response.data)
          ? response.data
          : response.data?.data || [];

        // Only courses with an existing offering configuration
        this.offerings = courses.filter(
          (course) =>
            course.number_of_hours !== null &&
            course.number_of_hours !== undefined &&
            course.sequence_number !== null &&
            course.sequence_number !== undefined,
        );
      } catch (error) {
        console.error("Failed to load offerings:", error);
        this.offerings = [];
      }
    },

    initializeSelectedCourses() {
      if (!this.isEditing || !this.initialData?.length) {
        this.selectedCourses = [];
        return;
      }

      this.selectedCourses = this.initialData.map((offering) => {
        const courseId = this.getOfferingCourseId(offering);

        const course = this.courses.find(
          (item) => Number(item.course_id) === Number(courseId),
        );

        return {
          id: course?.course_id ?? null,
          course_id: courseId,

          course_code: course?.course_code || offering.course_code || "",
          course_title: course?.course_title || offering.course_title || "",

          course_level: course?.course_level ?? null,
          course_lec: course?.course_lec ?? 0,
          course_lab: course?.course_lab ?? 0,
          course_semester: course?.course_semester ?? null,

          number_of_hours:
            course?.number_of_hours ?? offering.number_of_hours ?? "",
          sequence_number:
            Number(course?.sequence_number ?? offering.sequence_number) || 1,
        };
      });
    },

    isCourseSelected(courseId) {
      return this.selectedCourses.some(
        (item) => Number(item.course_id) === Number(courseId),
      );
    },

    toggleCourse(course) {
      const courseId = Number(course.course_id);

      if (this.isCourseSelected(courseId)) {
        this.removeCourse(courseId);
        return;
      }

      this.selectedCourses.push({
        id: course.course_id,
        course_id: courseId,

        course_code: course.course_code,
        course_title: course.course_title,
        course_level: course.course_level,
        course_lec: course.course_lec,
        course_lab: course.course_lab,
        course_semester: course.course_semester,

        number_of_hours: course.number_of_hours ?? "",
        sequence_number:
          Number(course.sequence_number) || this.getNextSequenceOrder(),
      });
    },

    getNextSequenceOrder() {
      return this.selectedCourses.length + 1;
    },

    removeCourse(courseId) {
      this.selectedCourses = this.selectedCourses.filter(
        (item) => Number(item.course_id) !== Number(courseId),
      );
    },

    toggleSelectAll() {
      if (this.allVisibleSelected) {
        const visibleIds = this.filteredAvailableCourses.map((course) =>
          Number(course.course_id),
        );

        this.selectedCourses = this.selectedCourses.filter(
          (item) => !visibleIds.includes(Number(item.course_id)),
        );

        return;
      }

      this.filteredAvailableCourses.forEach((course) => {
        if (!this.isCourseSelected(course.course_id)) {
          this.toggleCourse(course);
        }
      });
    },

    validateSelectedCourses() {
      if (!this.$refs.offeringForm.checkValidity()) {
        this.$refs.offeringForm.reportValidity();
        return false;
      }

      if (!this.currentProgramId) {
        toast.warning("Your account has no assigned program.");
        return false;
      }

      if (!this.selectedCourses.length) {
        toast.warning("Please select at least one course.");
        return false;
      }

      const invalid = this.selectedCourses.find(
        (item) =>
          item.number_of_hours === "" ||
          item.number_of_hours === null ||
          !Number.isFinite(Number(item.number_of_hours)) ||
          Number(item.number_of_hours) <= 0 ||
          item.sequence_number === "" ||
          item.sequence_number === null ||
          !Number.isInteger(Number(item.sequence_number)) ||
          Number(item.sequence_number) < 1,
      );

      if (invalid) {
        toast.warning(
          `Please complete the offering details for ${invalid.course_code}.`,
        );
        return false;
      }

      const courseIds = this.selectedCourses.map((item) =>
        Number(item.course_id),
      );

      if (new Set(courseIds).size !== courseIds.length) {
        toast.warning("Duplicate courses are not allowed.");
        return false;
      }

      return true;
    },
    async saveOfferings() {
      if (!this.validateSelectedCourses()) return;

      try {
        this.saving = true;

        const requests = this.selectedCourses.map((course) => {
          const payload = {
            number_of_hours: Number(course.number_of_hours),
            sequence_number: Number(course.sequence_number),
          };

          console.log(`Saving ${course.course_code}:`, payload);

          return axios.patch(
            `${this.getApiUrl()}/courses/update-course-offering/${
              course.course_id
            }`,
            payload,
          );
        });

        await Promise.all(requests);

        await this.fetchCourses();
        await this.loadOfferings();

        toast.success("Course offerings successfully updated.");

        this.$emit("offerings-updated");
        this.closeModal();
      } catch (error) {
        console.error(
          "Failed to save course offerings:",
          error.response?.data || error,
        );

        toast.error(
          error.response?.data?.message || "Failed to save course offerings.",
        );
      } finally {
        this.saving = false;
      }
    },

    async deleteOffering(item) {
      if (!item.id) {
        this.removeCourse(item.course_id);
        return;
      }

      const confirmed = window.confirm(
        `Remove ${item.course_code} from the offering plan?`,
      );

      if (!confirmed) return;

      try {
        this.saving = true;

        await axios.delete(
          `${this.getApiUrl()}/course-offering-plans/${item.id}`,
        );

        this.selectedCourses = this.selectedCourses.filter(
          (course) => Number(course.course_id) !== Number(item.course_id),
        );

        await this.loadOfferings();

        toast.success("Course offering deleted successfully.");
      } catch (error) {
        console.error("Failed to delete offering:", error);

        toast.error(
          error.response?.data?.message || "Failed to delete course offering.",
        );
      } finally {
        this.saving = false;
      }
    },

    closeModal() {
      if (this.saving) return;

      this.selectedCourses = [];
      this.searchQuery = "";
      this.availableCourseSemester = "";
      this.availableCourseLevel = "";
      this.showAvailableSemesterDropdown = false;
      this.showAvailableYearLevelDropdown = false;
      this.showOfferingConfiguration = false;
      this.showAvailableCourses = true;

      this.$emit("close");
    },
  },
};
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  overflow-x: hidden;
  overflow-y: auto;
  background: rgba(15, 23, 42, 0.45);
}

@supports (height: 100dvh) {
  .modal-overlay {
    min-height: 100dvh;
  }
}

@keyframes fadeInUp {
  from {
    transform: translateY(40px);
    opacity: 0;
  }

  to {
    transform: translateY(0);
    opacity: 1;
  }
}
</style>
