<template>
  <div class="min-h-screen rounded-xl bg-[#F4F7F5] p-2 text-gray-800">
    <!-- TOP BAR -->
    <div
      class="mb-2 flex flex-col gap-4 rounded-2xl border border-white/80 bg-white/90 p-5 shadow-sm backdrop-blur md:flex-row md:items-center md:justify-between"
    >
      <div>
        <p
          class="text-xs font-semibold uppercase tracking-[0.25em] text-defaultGreen"
        >
          Curriculum Report
        </p>
        <h1 class="mt-1 text-2xl font-bold tracking-tight text-gray-900">
          {{ currentInstituteName }}
        </h1>
      </div>

      <div class="flex flex-col gap-3 sm:flex-row sm:items-center">
        <!-- Program Select -->
        <div class="relative w-full sm:w-[22rem]">
          <!-- Dropdown Trigger -->
          <button
            type="button"
            @click="isProgramDropdownOpen = !isProgramDropdownOpen"
            class="flex h-11 w-full items-center justify-between rounded-xl border border-gray-200 bg-gray-50 px-4 text-sm font-semibold text-gray-800 outline-none transition hover:border-defaultGreen hover:bg-white focus:border-defaultGreen focus:ring-4 focus:ring-green-100"
          >
            <span class="truncate">
              {{ selectedProgramData?.program_name || "Select a program" }}
            </span>

            <icon
              name="chevron-down"
              class="shrink-0 text-gray-500 transition-transform"
              :class="{ 'rotate-180': isProgramDropdownOpen }"
            />
          </button>

          <!-- Dropdown Options -->
          <div
            v-if="isProgramDropdownOpen"
            class="absolute left-0 right-0 z-50 mt-2 overflow-hidden rounded-xl border border-gray-100 bg-white shadow-xl"
          >
            <div class="border-b border-gray-100 px-4 py-3">
              <p
                class="text-xs font-semibold uppercase tracking-wide text-gray-400"
              >
                Program Options
              </p>
            </div>

            <div class="max-h-[260px] overflow-y-auto p-1.5">
              <button
                v-for="program in uniquePrograms"
                :key="program.program_id"
                type="button"
                @click="
                  selectedProgram = program.program_id;
                  isProgramDropdownOpen = false;
                "
                class="flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left transition hover:bg-green-50"
                :class="
                  String(selectedProgram) === String(program.program_id)
                    ? 'bg-green-50'
                    : ''
                "
              >
                <div class="min-w-0">
                  <p class="truncate text-sm font-semibold text-gray-800">
                    {{ program.program_name }}
                  </p>
                  <p class="text-xs text-gray-500">
                    {{ program.program_code }}
                  </p>
                </div>

                <span
                  class="shrink-0 rounded-full px-2.5 py-1 text-[11px] font-semibold"
                  :class="
                    String(selectedProgram) === String(program.program_id)
                      ? 'bg-green-100 text-green-700'
                      : 'bg-gray-100 text-gray-500'
                  "
                >
                  {{
                    String(selectedProgram) === String(program.program_id)
                      ? "Selected"
                      : "Select"
                  }}
                </span>
              </button>

              <div
                v-if="uniquePrograms.length === 0"
                class="px-4 py-6 text-center text-sm text-gray-400"
              >
                No programs found
              </div>
            </div>
          </div>
        </div>

        <!-- School Year Select -->
        <div class="">
          <input
            id="schoolYear"
            type="text"
            :value="
              availableSchoolYears.find(
                (year) => year.id === selectedSchoolYear,
              )?.label || 'No school year available'
            "
            readonly
            class="h-11 w-[6vw] rounded-xl border border-gray-200 bg-gray-100 px-4 text-sm font-semibold text-center text-gray-700 outline-none cursor-not-allowed"
          />
        </div>

        <!-- Generate Report -->
        <button
          type="button"
          @click="toggleGenerate"
          class="inline-flex h-11 items-center justify-center gap-2 rounded-xl bg-defaultGreen px-5 text-sm font-semibold text-white shadow-md transition hover:bg-green-700"
        >
          <icon :name="'circle-add'" />
          Generate Report
        </button>
      </div>
    </div>

    <!-- CONTENT -->
    <div
      v-if="groupedCourses.length"
      class="h-[82vh] overflow-auto rounded-2xl border border-gray-100 bg-white p-6 shadow-xl shadow-gray-200/60"
    >
      <!-- GROUPED TABLES -->
      <div class="space-y-6">
        <div
          v-for="(group, index) in groupedCourses"
          :key="index"
          class="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm"
        >
          <div
            class="flex flex-col gap-1 border-b border-gray-100 bg-gray-50/80 px-5 py-4 sm:flex-row sm:items-center sm:justify-between"
          >
            <div>
              <h3 class="text-base font-bold text-gray-900">
                {{ formatYearLevel(group.level) }}
              </h3>
              <p class="text-sm font-medium text-defaultGreen">
                {{ formatSemester(group.semester) }}
              </p>
            </div>

            <div
              class="w-fit rounded-full bg-green-100 px-3 py-1 text-xs font-bold text-defaultGreen"
            >
              {{ group.courses.length }} Courses
            </div>
          </div>

          <div class="overflow-x-auto">
            <table class="min-w-full table-fixed text-sm">
              <thead>
                <tr
                  class="bg-white text-xs uppercase tracking-wide text-gray-500"
                >
                  <th class="w-[10%] px-5 py-3 text-left font-bold">Code</th>
                  <th class="w-[30%] px-5 py-3 text-left font-bold">
                    Description
                  </th>
                  <th class="w-[9%] px-5 py-3 text-center font-bold">Sem</th>
                  <th class="w-[9%] px-5 py-3 text-center font-bold">Level</th>
                  <th class="w-[9%] px-5 py-3 text-center font-bold">Lec</th>
                  <th class="w-[9%] px-5 py-3 text-center font-bold">Lab</th>
                  <th class="w-[10%] px-5 py-3 text-center font-bold">Units</th>
                  <th class="w-[14%] px-5 py-3 text-left font-bold">
                    Requisite
                  </th>
                </tr>
              </thead>

              <tbody class="divide-y divide-gray-100">
                <tr
                  v-for="course in group.courses"
                  :key="course.course_id"
                  class="transition duration-200 hover:bg-green-50/70"
                >
                  <td class="px-5 py-3 font-bold text-defaultGreen">
                    {{ course.course_code }}
                  </td>

                  <td class="px-5 py-3 text-gray-700">
                    {{ course.course_description || course.course_title }}
                  </td>

                  <td class="px-5 py-3 text-center text-gray-600">
                    {{ course.course_semester }}
                  </td>

                  <td class="px-5 py-3 text-center text-gray-600">
                    {{ course.course_level }}
                  </td>

                  <td class="px-5 py-3 text-center text-gray-600">
                    {{ course.course_lec }}
                  </td>

                  <td class="px-5 py-3 text-center text-gray-600">
                    {{ course.course_lab }}
                  </td>

                  <td class="px-5 py-3 text-center">
                    <span
                      class="inline-flex min-w-8 items-center justify-center rounded-full bg-gray-100 px-2 py-1 text-xs font-bold text-gray-700"
                    >
                      {{ course.course_lec + course.course_lab }}
                    </span>
                  </td>

                  <td class="px-5 py-3 text-gray-600">
                    <span
                      v-if="course.course_requisite"
                      class="inline-flex rounded-full bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-700"
                    >
                      {{ course.course_requisite }}
                    </span>
                    <span v-else class="text-xs text-gray-400">None</span>
                  </td>
                </tr>

                <!-- TOTAL -->
                <tr class="bg-gray-50 font-bold text-gray-800">
                  <td colspan="6" class="px-5 py-4 text-right">
                    Total Credit Units
                  </td>
                  <td class="px-5 py-4 text-center text-defaultGreen">
                    {{
                      group.courses.reduce(
                        (sum, course) =>
                          sum + course.course_lec + course.course_lab,
                        0,
                      )
                    }}
                  </td>
                  <td></td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- NO COURSES -->
    <div
      v-else-if="selectedProgram"
      class="flex h-[70vh] flex-col items-center justify-center rounded-2xl border border-dashed border-gray-200 bg-white text-center shadow-sm"
    >
      <div
        class="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-green-50 text-defaultGreen"
      >
        <icon :name="'book'" />
      </div>
      <h2 class="text-lg font-bold text-gray-800">No courses found</h2>
      <p class="mt-1 text-sm text-gray-500">
        No curriculum courses are available for this selected program.
      </p>
    </div>

    <!-- SELECT PROGRAM EMPTY STATE -->
    <div
      v-else
      class="flex h-[70vh] flex-col items-center justify-center rounded-2xl border border-gray-100 bg-white text-center shadow-sm"
    >
      <div
        class="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-green-50 text-defaultGreen"
      >
        <icon :name="'book'" />
      </div>
      <h2 class="text-lg font-bold text-gray-800">Select a program</h2>
      <p class="mt-1 text-sm text-gray-500">
        Choose a program above to view the curriculum checklist.
      </p>
    </div>
  </div>
</template>

<script>
import icon from "@/assets/icon.vue";
import { mapState } from "pinia";
import { useFetchDataStore } from "@/store/fetch-data-store";

export default {
  name: "ViewReportCurriculumPage",

  components: {
    icon,
  },

  data() {
    return {
      selectedProgram: "",
      selectedSchoolYear: "",
      instituteId: null,
      isProgramDropdownOpen: false,
    };
  },

  computed: {
    ...mapState(useFetchDataStore, [
      "detailedReportCurriculum",
      "curriculum_courses",
      "programs",
    ]),
    availableSchoolYears() {
      if (!this.selectedProgram || !this.instituteId) return [];

      const years = this.curriculum_courses
        .filter((item) => {
          return (
            String(item.curriculum?.institute_id) ===
              String(this.instituteId) &&
            String(item.curriculum?.program_id) === String(this.selectedProgram)
          );
        })
        .map((item) => {
          const start = item.curriculum?.curriculum_start_year;
          const end = item.curriculum?.curriculum_end_year;

          if (!start || !end) return null;

          return {
            id: `${start}-${end}`,
            start_year: start,
            end_year: end,
            label: `${start}-${end}`,
          };
        })
        .filter(Boolean);

      return [...new Map(years.map((year) => [year.id, year])).values()];
    },
    currentInstituteName() {
      const program = this.programs.find(
        (p) => String(p.institute_id) === String(this.instituteId),
      );

      if (program?.institute?.institute_name) {
        return program.institute.institute_name;
      }

      const report = this.detailedReportCurriculum.find(
        (item) => String(item.institute_id) === String(this.instituteId),
      );

      return report?.institute_name || "No institute name found";
    },

    uniquePrograms() {
      if (!this.instituteId) return [];

      return this.programs
        .filter(
          (program) =>
            String(program.institute_id) === String(this.instituteId),
        )
        .map((program) => ({
          program_id: program.program_id,
          program_name: program.program_name,
          program_code: program.program_code,
        }));
    },

    selectedProgramData() {
      return this.programs.find(
        (program) =>
          String(program.program_id) === String(this.selectedProgram) &&
          String(program.institute_id) === String(this.instituteId),
      );
    },

    filteredCourses() {
      if (
        !this.selectedProgram ||
        !this.selectedSchoolYear ||
        !this.instituteId
      )
        return [];

      return (this.curriculum_courses || [])
        .filter((item) => {
          const curriculum = item.curriculum;

          return (
            String(curriculum?.institute_id) === String(this.instituteId) &&
            String(curriculum?.program_id) === String(this.selectedProgram) &&
            `${curriculum?.curriculum_start_year}-${curriculum?.curriculum_end_year}` ===
              String(this.selectedSchoolYear)
          );
        })
        .map((item) => ({
          curriculum_course_id: item.curriculum_course_id,
          curriculum: item.curriculum,
          course_id: item.course?.course_id,
          course_code: item.course?.course_code,
          course_title: item.course?.course_title,
          course_description:
            item.course?.course_title || item.course?.course_description,
          course_semester: item.course?.course_semester,
          course_level: item.course?.course_level,
          course_lec: Number(item.course?.course_lec || 0),
          course_lab: Number(item.course?.course_lab || 0),
          course_requisite: item.course?.course_requisite || "",
        }));
    },
    groupedCourses() {
      const groups = {};

      this.filteredCourses.forEach((course) => {
        const key = `${course.course_level}-${course.course_semester}`;

        if (!groups[key]) {
          groups[key] = {
            level: course.course_level,
            semester: course.course_semester,
            courses: [],
          };
        }

        groups[key].courses.push(course);
      });

      return Object.values(groups).sort((a, b) => {
        if (a.level === b.level) return a.semester - b.semester;
        return a.level - b.level;
      });
    },
  },

  watch: {
    uniquePrograms: {
      immediate: true,
      handler(programs) {
        if (!this.selectedProgram && programs.length) {
          this.selectedProgram = programs[0].program_id;
        }
      },
    },
    selectedProgram() {
      this.selectedSchoolYear = "";
      this.$nextTick(() => {
        if (this.availableSchoolYears.length) {
          this.selectedSchoolYear = this.availableSchoolYears[0].id;
        }
      });
    },
  },

  methods: {
    formatYearLevel(level) {
      switch (Number(level)) {
        case 1:
          return "First Year";
        case 2:
          return "Second Year";
        case 3:
          return "Third Year";
        case 4:
          return "Fourth Year";
        default:
          return `Year ${level}`;
      }
    },

    formatSemester(sem) {
      switch (Number(sem)) {
        case 1:
          return "First Semester";
        case 2:
          return "Second Semester";
        default:
          return `Semester ${sem}`;
      }
    },

    toggleGenerate() {
      window.print();
    },
  },

  async mounted() {
    const store = useFetchDataStore();

    this.instituteId = Number(this.$route.params.institute_id);

    const { program_id } = this.$route.query;

    if (program_id) {
      this.selectedProgram = Number(program_id);
    }

    await Promise.all([
      store.fetchPrograms(),
      store.fetchReportCurriculum(),
      store.fetchCurriculumCourses(),
    ]);
  },
};
</script>
