<template>
  <div class="w-full space-y-5 bg-slate-50 p-4 sm:p-6">
    <!-- Page Header -->
    <div
      class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between"
    >
      <div>
        <div
          class="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-blue-700"
        >
          <span class="h-2 w-2 rounded-full bg-blue-600"></span>
          Graduate School
        </div>
        <h2 class="mt-1 text-2xl font-bold tracking-tight text-slate-800">
          Class Schedule
        </h2>
        <p class="mt-1 text-sm text-slate-500">
          Academic Year 2026–2027 · First Semester
        </p>
      </div>

      <div class="flex flex-wrap gap-2">
        <button
          @click="window.print()"
          class="rounded-lg bg-blue-700 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-800"
        >
          Print Schedule
        </button>
      </div>
    </div>

    <!-- Schedule Information -->
    <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
      <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-medium text-slate-500">Academic Unit</p>
        <p class="mt-1 text-sm font-bold text-slate-800">Graduate School</p>
      </div>
      <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-medium text-slate-500">Academic Year</p>
        <p class="mt-1 text-sm font-bold text-slate-800">2026–2027</p>
      </div>
      <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-medium text-slate-500">Total Courses</p>
        <p class="mt-1 text-sm font-bold text-slate-800">{{ totalCourses }}</p>
      </div>
    </div>

    <!-- Schedule Table -->
    <div
      class="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm"
    >
      <div
        class="flex flex-col gap-2 border-b border-slate-200 px-5 py-4 sm:flex-row sm:items-center sm:justify-between"
      >
        <div>
          <h3 class="text-sm font-bold text-slate-800">
            Graduate Class Schedule
          </h3>
          <p class="mt-1 text-xs text-slate-500">
            Course distribution and faculty assignments
          </p>
        </div>
        <span
          class="w-fit rounded-md bg-blue-50 px-3 py-1.5 text-xs font-semibold text-blue-700"
        >
          August – December
        </span>
      </div>

      <div class="overflow-x-auto">
        <table
          class="w-full min-w-[1450px] table-fixed border-collapse text-xs"
        >
          <colgroup>
            <col class="w-[100px]" />
            <col class="w-[230px]" />
            <col class="w-[100px]" />
            <col class="w-[190px]" />
            <col v-for="date in dateColumns" :key="date.key" class="w-[38px]" />
          </colgroup>

          <thead class="sticky top-0 z-10">
            <!-- Month Header -->
            <tr class="bg-slate-800 text-white">
              <th
                colspan="4"
                class="border border-slate-700 px-3 py-3 text-left font-bold uppercase tracking-wider"
              >
                Subject Information
              </th>

              <th
                v-for="month in months"
                :key="month.name"
                :colspan="month.dates.length"
                class="border border-slate-700 px-2 py-3 text-center text-[11px] font-bold uppercase tracking-wider"
              >
                {{ month.name }}
              </th>
            </tr>

            <!-- Column Header -->
            <tr class="bg-slate-100 text-slate-600">
              <th class="border border-slate-200 px-3 py-3 text-left font-bold">
                Course No.
              </th>
              <th class="border border-slate-200 px-3 py-3 text-left font-bold">
                Course Description
              </th>
              <th
                class="border border-slate-200 px-2 py-3 text-center font-bold"
              >
                Room
              </th>
              <th class="border border-slate-200 px-3 py-3 text-left font-bold">
                Faculty
              </th>

              <th
                v-for="date in dateColumns"
                :key="date.key"
                class="border border-slate-200 px-0.5 py-3 text-center font-bold"
              >
                {{ date.day }}
              </th>
            </tr>
          </thead>

          <tbody>
            <template v-for="group in scheduleGroups" :key="group.year">
              <!-- Year Group -->
              <tr class="bg-blue-50">
                <td
                  :colspan="4 + dateColumns.length"
                  class="border border-blue-100 px-4 py-2.5 font-bold uppercase tracking-wider text-blue-800"
                >
                  <span
                    class="mr-2 inline-block h-1.5 w-1.5 rounded-full bg-blue-600"
                  ></span>
                  {{ group.year }}
                </td>
              </tr>

              <!-- Course Rows -->
              <tr
                v-for="(course, index) in group.courses"
                :key="course.courseNo"
                class="transition-colors hover:bg-slate-50"
                :class="index % 2 === 0 ? 'bg-white' : 'bg-slate-50/50'"
              >
                <td
                  class="border border-slate-200 px-3 py-3 font-bold text-blue-700"
                >
                  {{ course.courseNo }}
                </td>

                <td
                  class="border border-slate-200 px-3 py-3 font-medium leading-relaxed text-slate-700"
                >
                  {{ course.description }}
                </td>

                <td
                  class="border border-slate-200 px-2 py-3 text-center text-slate-600"
                >
                  {{ course.room }}
                </td>

                <td
                  class="border border-slate-200 px-3 py-3 font-semibold text-slate-800"
                  :style="{
                    backgroundColor: course.color + '45',
                    borderLeft: `3px solid ${course.color}`,
                  }"
                >
                  {{ course.faculty }}
                </td>

                <td
                  v-for="date in dateColumns"
                  :key="date.key"
                  class="border border-slate-200 p-0 text-center"
                  :style="{
                    backgroundColor: course.scheduleDates.includes(date.key)
                      ? course.color
                      : 'transparent',
                  }"
                >
                  <span
                    v-if="course.scheduleDates.includes(date.key)"
                    class="font-bold text-slate-800"
                  >
                    ✓
                  </span>
                </td>
              </tr>
            </template>

            <!-- Requested Courses -->
            <tr>
              <td
                :colspan="4 + dateColumns.length"
                class="border border-amber-200 bg-amber-50 px-4 py-3 font-bold text-amber-800"
              >
                Requested Courses — MIT 2
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Footer -->
      <div
        class="flex flex-col gap-2 border-t border-slate-200 bg-slate-50 px-5 py-3 sm:flex-row sm:items-center sm:justify-between"
      >
        <p class="text-xs text-slate-500">Generated Class Schedule</p>
        <p class="text-xs font-medium text-slate-600">
          Graduate School | SY 2026–2027
        </p>
      </div>
    </div>

    <!-- Legend -->
    <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <h4
        class="mb-3 text-xs font-bold uppercase tracking-wider text-slate-600"
      >
        Schedule Legend
      </h4>
      <div class="flex flex-wrap gap-x-5 gap-y-3">
        <div
          v-for="(course, index) in legendCourses"
          :key="index"
          class="flex items-center gap-2"
        >
          <span
            class="h-3 w-3 rounded-sm border border-slate-300"
            :style="{ backgroundColor: course.color }"
          ></span>
          <span class="text-xs text-slate-600">{{ course.courseNo }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "tableGraduateScheduled",

  data() {
    return {
      months: [
        {
          name: "AUGUST",
          dates: [
            { day: 8, key: "aug-08" },
            { day: 15, key: "aug-15" },
            { day: 16, key: "aug-16" },
            { day: 22, key: "aug-22" },
            { day: 23, key: "aug-23" },
            { day: 29, key: "aug-29" },
            { day: 30, key: "aug-30" },
          ],
        },
        {
          name: "SEPTEMBER",
          dates: [
            { day: 5, key: "sep-05" },
            { day: 12, key: "sep-12" },
            { day: 13, key: "sep-13" },
            { day: 19, key: "sep-19" },
            { day: 20, key: "sep-20" },
            { day: 26, key: "sep-26" },
            { day: 27, key: "sep-27" },
          ],
        },
        {
          name: "OCTOBER",
          dates: [
            { day: 3, key: "oct-03" },
            { day: 10, key: "oct-10" },
            { day: 11, key: "oct-11" },
            { day: 17, key: "oct-17" },
            { day: 18, key: "oct-18" },
            { day: 24, key: "oct-24" },
            { day: 25, key: "oct-25" },
          ],
        },
        {
          name: "NOVEMBER",
          dates: [
            { day: 7, key: "nov-07" },
            { day: 14, key: "nov-14" },
            { day: 21, key: "nov-21" },
            { day: 22, key: "nov-22" },
            { day: 28, key: "nov-28" },
            { day: 29, key: "nov-29" },
          ],
        },
        {
          name: "DECEMBER",
          dates: [
            { day: 5, key: "dec-05" },
            { day: 12, key: "dec-12" },
          ],
        },
      ],

      scheduleGroups: [
        {
          year: "1st Year",
          courses: [
            {
              courseNo: "MIT01",
              description: "Elements of Research, Statistics, and Analytics",
              room: "IC AES",
              faculty: "Dr. Mark Van M. Buladaco",
              color: "#A7D9F5",
              scheduleDates: [
                "aug-08",
                "aug-15",
                "aug-16",
                "aug-22",
                "aug-23",
                "aug-29",
                "aug-30",
              ],
            },
            {
              courseNo: "MIT001",
              description: "Advances Operating Systems and Networking",
              room: "IC AES",
              faculty: "Ms. Jonilyn T. Dabalos",
              color: "#FFE26B",
              scheduleDates: [
                "nov-07",
                "nov-14",
                "nov-21",
                "nov-22",
                "nov-28",
                "nov-29",
              ],
            },
            {
              courseNo: "MIT002",
              description: "Advance Database Systems",
              room: "IC AES",
              faculty: "Mr. Rogelio A. Masangkay",
              color: "#F7D47B",
              scheduleDates: [
                "sep-05",
                "sep-12",
                "sep-13",
                "sep-19",
                "sep-20",
                "sep-26",
                "sep-27",
              ],
            },
            {
              courseNo: "MIT003",
              description: "Technology and Project Management",
              room: "IC AES",
              faculty: "Dr. Refir Erlinda E. Cudat",
              color: "#91CF9B",
              scheduleDates: [
                "oct-03",
                "oct-10",
                "oct-11",
                "oct-17",
                "oct-18",
                "oct-24",
                "oct-25",
              ],
            },
          ],
        },
        {
          year: "2nd Year",
          courses: [
            {
              courseNo: "MITM05",
              description: "Data Mining",
              room: "Comlab 2",
              faculty: "Dr. Ian Val Delos Reyes",
              color: "#A7D9F5",
              scheduleDates: [
                "sep-05",
                "sep-12",
                "sep-13",
                "sep-19",
                "sep-20",
                "sep-26",
                "sep-27",
              ],
            },
            {
              courseNo: "MITM06",
              description: "Information Security and Assurance",
              room: "Comlab 2",
              faculty: "Dr. Marianne A. Rebotera",
              color: "#D5A4C6",
              scheduleDates: [
                "oct-03",
                "oct-10",
                "oct-11",
                "oct-17",
                "oct-18",
                "oct-24",
                "oct-25",
              ],
            },
            {
              courseNo: "MIT01A",
              description: "Capstone Project 1",
              room: "Comlab 1",
              faculty: "Dr. Hazel A. Gameng",
              color: "#EAA77E",
              scheduleDates: [
                "aug-08",
                "aug-15",
                "aug-16",
                "aug-22",
                "aug-23",
                "aug-29",
                "aug-30",
              ],
            },
            {
              courseNo: "MIT01B",
              description: "Capstone Project 2",
              room: "Comlab 1",
              faculty: "Dr. Hazel A. Gameng",
              color: "#EAA77E",
              scheduleDates: [
                "sep-05",
                "sep-12",
                "sep-13",
                "sep-19",
                "sep-20",
                "sep-26",
                "sep-27",
              ],
            },
          ],
        },
      ],
    };
  },

  computed: {
    dateColumns() {
      return this.months.flatMap((month) => month.dates);
    },

    totalCourses() {
      return this.scheduleGroups.reduce(
        (total, group) => total + group.courses.length,
        0,
      );
    },

    legendCourses() {
      return this.scheduleGroups.flatMap((group) => group.courses);
    },
  },
};
</script>

<style scoped>
@media print {
  @page {
    size: landscape;
    margin: 8mm;
  }

  .bg-slate-50 {
    background: white !important;
  }

  .shadow-sm {
    box-shadow: none !important;
  }

  button {
    display: none !important;
  }

  .overflow-x-auto {
    overflow: visible !important;
  }

  table {
    min-width: 0 !important;
    font-size: 7px !important;
  }

  th,
  td {
    padding: 3px 2px !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
}
</style>
