<template>
  <div class="min-h-screen w-full space-y-2.5 bg-slate-50 mt-2">
    <!-- Filters -->

    <div class="w-full sm:grid-cols-2 flex justify-between">
      <!-- Selected Year Dropdown -->
      <div class="dropdown-container w-[10vw]">
        <div class="dropdown-wrapper">
          <div
            class="dropdown-input cursor-pointer flex items-center justify-between border-gray-200 border shadow-none rounded-xl"
            role="button"
            tabindex="0"
            :aria-expanded="showYearDropdown"
            @click="showYearDropdown = !showYearDropdown"
            @keydown.enter.prevent="showYearDropdown = !showYearDropdown"
            @keydown.space.prevent="showYearDropdown = !showYearDropdown"
          >
            <span :class="selectedYear !== 'all' ? '' : 'text-gray-400'">
              {{ selectedYear === "all" ? "All Year Levels" : selectedYear }}
            </span>

            <svg
              class="w-4 h-4 ml-2 transition-transform duration-200"
              :class="{ 'rotate-180': showYearDropdown }"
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

          <div v-if="showYearDropdown" class="dropdown-menu">
            <div
              class="dropdown-item"
              @click="
                selectedYear = 'all';
                showYearDropdown = false;
              "
            >
              All Year Levels
            </div>

            <div
              v-for="group in scheduleGroups"
              :key="group.year"
              class="dropdown-item"
              @click="
                selectedYear = group.year;
                showYearDropdown = false;
              "
            >
              {{ group.year }}
            </div>
          </div>
        </div>
      </div>
      <div class="per-page-container">
        <!-- Search Input -->
        <div class="w-[20vw]">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search course, faculty, program..."
            class="w-full dropdown-input border-gray-200 border shadow-none rounded-xl outline-none focus:border-blue-400"
          />
        </div>
        <!-- <button @click="openGenerateConfirmation" class="btn-generate">
          <div class="btn-generate-icon">
            <icon name="arrow-path" />
          </div>
          <span class="btn-generate-text">Generate</span>
        </button> -->
      </div>
    </div>

    <!-- Course Cards -->

    <div
      v-if="filteredScheduleGroups.length"
      class="space-y-8 w-full max-h-screen overflow-y-auto overflow-x-hidden h-[70vh]"
    >
      <!-- Group by Year Level -->
      <section
        v-for="group in filteredScheduleGroups"
        :key="group.year"
        class="space-y-4"
      >
        <!-- Year Header -->
        <div
          class="flex items-center justify-between border-b border-slate-200 pb-3"
        >
          <div class="flex items-center gap-3">
            <div
              class="flex h-10 w-10 items-center justify-center rounded-xl border text-emerald-700"
            >
              <icon name="academic-cap" />
            </div>

            <div>
              <h3 class="text-base font-bold text-slate-800">
                {{ group.year }}
              </h3>

              <p class="mt-0.5 text-xs text-slate-500">
                Scheduled courses for {{ group.year }}
              </p>
            </div>
          </div>

          <span class="px-3 text-xs font-semibold text-emerald-700">
            {{ group.courses.length }}
            {{ group.courses.length === 1 ? "Course" : "Courses" }}
          </span>
        </div>

        <!-- Course Cards -->
        <div class="grid grid-cols-2 gap-4">
          <article
            v-for="course in group.courses"
            :key="course.course_id + '-' + course.type"
            class="group overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:border-emerald-200 hover:shadow-lg"
          >
            <!-- Header -->
            <div
              class="relative border-b border-emerald-100 bg-defaultGreen p-4"
            >
              <div class="flex items-start justify-between gap-3">
                <div class="flex min-w-0 items-start gap-3">
                  <!-- <div
                    class="mt-0.5 h-10 w-1 shrink-0 rounded-full"
                    :style="{ backgroundColor: course.color }"
                  ></div> -->

                  <div class="min-w-0">
                    <div class="flex flex-wrap items-center gap-2">
                      <h4
                        class="text-sm font-semibold tracking-wide text-white"
                      >
                        {{ course.courseNo }}
                      </h4>

                      <span
                        class="rounded-full px-2 py-0.5 text-[9px] font-bold uppercase tracking-wide"
                        :class="
                          course.type === 'Laboratory'
                            ? 'bg-white text-blue-700'
                            : 'bg-white text-defaultGreen'
                        "
                      >
                        {{ course.type }}
                      </span>
                    </div>

                    <p
                      class="mt-1.5 text-sm font-normal leading-relaxed text-white"
                    >
                      {{ course.description }}
                    </p>
                  </div>
                </div>

                <div class="flex shrink-0 flex-col items-end gap-2">
                  <span
                    class="rounded-full border border-white bg-white px-2.5 py-1 text-[10px] font-semibold text-defaultGreen"
                  >
                    {{ course.meetings[0]?.schedule_type || "Face to Face" }}
                  </span>

                  <p class="text-sm text-white">
                    {{ course.meetings[0]?.program_code || "Graduate Program" }}

                    <span v-if="course.meetings[0]?.set_name">
                      · {{ course.meetings[0].set_name }}
                    </span>
                  </p>
                </div>
              </div>
            </div>

            <!-- Information -->
            <div
              class="grid grid-cols-2 gap-x-4 gap-y-5 border-b border-slate-100 p-4"
            >
              <!-- Assigned Faculty -->
              <div class="flex min-w-0 items-start gap-2.5">
                <div
                  class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border text-defaultGreen"
                >
                  <icon name="one-user" />
                </div>

                <div class="min-w-0">
                  <p
                    class="text-[10px] font-semibold uppercase tracking-wider text-slate-400"
                  >
                    Assigned Faculty
                  </p>

                  <p class="mt-1 truncate text-xs font-semibold text-slate-700">
                    {{ course.meetings[0]?.faculty_name || "Not assigned" }}
                  </p>
                </div>
              </div>

              <!-- Assigned Room -->
              <div class="flex min-w-0 items-start gap-2.5">
                <div
                  class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border text-defaultGreen"
                >
                  <icon name="location" />
                </div>

                <div class="min-w-0">
                  <p
                    class="text-[10px] font-semibold uppercase tracking-wider text-slate-400"
                  >
                    Assigned Room
                  </p>

                  <p class="mt-1 truncate text-xs font-semibold text-slate-700">
                    {{ course.meetings[0]?.room_name || "Not assigned" }}
                  </p>
                </div>
              </div>

              <!-- Class Schedule -->
              <div class="flex min-w-0 items-start gap-2.5">
                <div
                  class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border text-defaultGreen"
                >
                  <icon name="time" />
                </div>

                <div class="min-w-0">
                  <p
                    class="text-[10px] font-semibold uppercase tracking-wider text-slate-400"
                  >
                    Class Schedule
                  </p>

                  <p class="mt-0.5 text-[11px] text-slate-500">
                    {{ course.meetings[0]?.time_slot || "N/A" }}
                  </p>
                </div>
              </div>

              <!-- Class Size -->
              <div class="flex min-w-0 items-start gap-2.5">
                <div
                  class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border text-defaultGreen"
                >
                  <icon name="compute1" />
                </div>

                <div class="min-w-0">
                  <p
                    class="text-[10px] font-semibold uppercase tracking-wider text-slate-400"
                  >
                    Class Size
                  </p>

                  <p class="mt-1 text-xs font-semibold text-slate-700">
                    {{ course.meetings[0]?.class_size ?? "N/A" }} students
                  </p>
                </div>
              </div>
            </div>

            <!-- Meeting Dates -->
            <div class="p-4">
              <div class="mb-3 flex items-center justify-between">
                <div>
                  <h5 class="text-xs font-bold text-slate-800">
                    Meeting Schedule
                  </h5>

                  <p class="mt-0.5 text-[10px] text-slate-400">
                    Overview of scheduled class dates
                  </p>
                </div>

                <span
                  class="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-[10px] font-semibold text-slate-600"
                >
                  {{ course.meetings.length }} Meetings
                </span>
              </div>

              <div class="grid grid-cols-3 gap-2 sm:grid-cols-5">
                <div
                  v-for="meeting in course.meetings"
                  :key="meeting.meeting_index + '-' + meeting.week_number"
                  class="rounded-lg border border-slate-200 bg-slate-50/60 px-2.5 py-3 transition-colors hover:border-emerald-200 hover:bg-emerald-50/50"
                >
                  <p
                    class="text-[9px] font-bold uppercase tracking-wider text-emerald-700"
                  >
                    Week {{ meeting.week_number }}
                  </p>

                  <p class="mt-1.5 text-xs font-bold text-slate-800">
                    {{ formatMeetingDate(meeting.scheduleDate) }}
                  </p>

                  <p class="mt-1 text-[10px] font-medium text-slate-500">
                    {{ meeting.day }}
                  </p>
                </div>
              </div>

              <!-- Footer -->
              <div
                class="mt-4 flex items-center justify-between gap-3 rounded-lg bg-gray-50 px-3 py-3"
              >
                <div class="flex items-center gap-2">
                  <div
                    class="flex h-8 w-8 items-center justify-center rounded-lg border text-defaultGreen"
                  >
                    <icon name="time" />
                  </div>

                  <div>
                    <p class="text-[10px] text-slate-400">Total Hours</p>

                    <p class="text-sm font-bold text-slate-800">
                      {{ course.meetings[0]?.course_total_hours || 0 }}
                      <span class="text-[10px] font-medium text-slate-500">
                        hrs
                      </span>
                    </p>
                  </div>
                </div>

                <div class="h-8 w-px bg-slate-200"></div>

                <div class="text-right">
                  <p class="text-[10px] text-slate-400">Hours / Meeting</p>

                  <p class="text-sm font-bold text-emerald-700">
                    {{ course.meetings[0]?.counted_hours || 0 }}
                    <span class="text-[10px] font-medium text-slate-500">
                      hrs
                    </span>
                  </p>
                </div>
              </div>
            </div>
          </article>
        </div>
      </section>
    </div>

    <!-- Empty State -->
    <div
      v-else
      class="rounded-xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center"
    >
      <div
        class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-slate-100"
      >
        <span class="text-xl text-slate-400">⌕</span>
      </div>

      <h3 class="mt-4 text-sm font-bold text-slate-800">
        No scheduled courses found
      </h3>

      <p class="mt-1 text-xs text-slate-500">
        Try changing your year-level filter or search keyword.
      </p>
    </div>

    <!-- Footer -->
    <div
      class="flex flex-col gap-2 border-t border-slate-200 pt-4 sm:flex-row sm:justify-between"
    >
      <p class="text-xs text-slate-400">Generated Class Schedule</p>
      <p class="text-xs font-medium text-slate-500">
        Graduate School · SY {{ academicYear }}
      </p>
    </div>
  </div>

  <div
    v-if="showConfirmationGenerateSchedule"
    class="fixed inset-0 flex items-center justify-center bg-black/30 z-50"
  >
    <div class="bg-white rounded-2xl shadow-2xl p-6 w-[25vw]">
      <!-- Header -->
      <div class="flex items-center justify-between border-b pb-3 mb-4">
        <div class="per-page-container">
          <icon
            name="exclamation-circle"
            class="w-7 h-7 p-1 rounded-lg bg-green-200 text-green-900"
          />

          <h3 class="text-lg font-semibold text-gray-800">
            Confirm Generation
          </h3>
        </div>
      </div>

      <div class="space-y-5">
        <p class="text-sm leading-relaxed text-gray-600">
          Please review the academic period below before proceeding with
          schedule generation.
        </p>

        <!-- Academic Period Details -->

        <div class="rounded-lg border border-gray-200 bg-white p-5">
          <!-- Header -->
          <div class="flex items-center gap-3 mb-5">
            <div>
              <p class="text-sm font-semibold text-gray-900">Academic Period</p>
              <p class="text-xs text-gray-500">Schedule generation coverage</p>
            </div>
          </div>

          <!-- Academic Details -->
          <div
            class="grid grid-cols-2 divide-x divide-gray-200 border-y border-gray-200"
          >
            <div class="py-4 pr-4">
              <p
                class="mb-2 text-xs font-medium uppercase tracking-wide text-gray-500"
              >
                School Year
              </p>
              <p class="text-lg font-semibold tracking-tight text-gray-900">
                {{ activeSchoolYear?.school_year_name || "-" }}
              </p>
            </div>

            <div class="py-4 pl-4">
              <p
                class="mb-2 text-xs font-medium uppercase tracking-wide text-gray-500"
              >
                Semester
              </p>
              <p class="text-lg font-semibold tracking-tight text-gray-900">
                {{
                  activeSchoolYear?.semester == 1
                    ? "1st Semester"
                    : activeSchoolYear?.semester == 2
                    ? "2nd Semester"
                    : activeSchoolYear?.semester || "-"
                }}
              </p>
            </div>
          </div>

          <!-- Footer -->
          <div class="flex items-start gap-2 pt-4">
            <p class="text-xs leading-relaxed text-gray-500">
              The schedule will be generated based on the academic period
              specified above.
            </p>
          </div>
        </div>

        <p class="text-xs text-gray-500 leading-relaxed">
          By proceeding, you confirm that the schedule will be generated for the
          academic period specified above.
        </p>
      </div>

      <!-- Buttons -->
      <div class="flex justify-center gap-2 text-sm mt-6">
        <button
          @click="showConfirmationGenerateSchedule = false"
          class="btn-cancel"
        >
          Cancel
        </button>

        <button
          @click="generateSchedule"
          class="btn-save disabled:opacity-70 disabled:cursor-not-allowed"
        >
          Yes, Generate
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import icon from "@/assets/icon.vue";
import axios from "axios";
import { toast } from "vue3-toastify";
import { eventBus } from "@/bus/event-bus";
export default {
  name: "tableGraduateScheduled",
  components: {
    icon,
  },
  data() {
    return {
      showConfirmSaved: false,
      showConfirmationGenerateSchedule: false,
      showYearDropdown: false,
      user: null,
      searchQuery: "",
      selectedYear: "all",
      academicYear: "2026-2027",
      semester: 1,

      // First semester: 2026
      // Second semester: 2027
      semesterStartDate: "2026-01-01",

      colors: [
        "#A7D9F5",
        "#FFE26B",
        "#F7D47B",
        "#91CF9B",
        "#D5A4C6",
        "#EAA77E",
        "#B7B5F5",
        "#91D8D0",
      ],

      // STATIC SCHEDULE DATA
      schedule_meetings: [
        {
          class_id: 1022,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "MIT004",
          course_id: 13526,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 1,
          meeting_index: 1,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3329,
          faculty_name: "Mariannie Rebortera",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "6.00",
        },
        {
          class_id: 1022,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "MIT004",
          course_id: 13526,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 2,
          meeting_index: 2,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3329,
          faculty_name: "Mariannie Rebortera",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "6.00",
        },
        {
          class_id: 1022,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "MIT004",
          course_id: 13526,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 3,
          meeting_index: 3,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3329,
          faculty_name: "Mariannie Rebortera",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "6.00",
        },
        {
          class_id: 1022,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "MIT004",
          course_id: 13526,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 4,
          meeting_index: 4,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3329,
          faculty_name: "Mariannie Rebortera",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "6.00",
        },
        {
          class_id: 1022,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "MIT004",
          course_id: 13526,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 5,
          meeting_index: 5,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3329,
          faculty_name: "Mariannie Rebortera",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "6.00",
        },
        {
          class_id: 1023,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MIT011B",
          course_id: 13534,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 1,
          meeting_index: 1,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3332,
          faculty_name: "Hazel Gameng",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "12.00",
        },
        {
          class_id: 1023,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MIT011B",
          course_id: 13534,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 2,
          meeting_index: 2,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3332,
          faculty_name: "Hazel Gameng",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "12.00",
        },
        {
          class_id: 1023,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MIT011B",
          course_id: 13534,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 3,
          meeting_index: 3,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3332,
          faculty_name: "Hazel Gameng",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "12.00",
        },
        {
          class_id: 1023,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MIT011B",
          course_id: 13534,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 4,
          meeting_index: 4,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3332,
          faculty_name: "Hazel Gameng",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "12.00",
        },
        {
          class_id: 1023,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MIT011B",
          course_id: 13534,
          program_id: 179,
          program_name: "Master in Information Technology",
          program_code: "MIT",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 5,
          meeting_index: 5,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 40,
          schedule_type: "face to face",
          faculty_id: 3332,
          faculty_name: "Hazel Gameng",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "12.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 601",
          course_id: 4053,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 1,
          meeting_index: 1,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3328,
          faculty_name: "Sabar Hasan",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 601",
          course_id: 4053,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 2,
          meeting_index: 2,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3328,
          faculty_name: "Sabar Hasan",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 601",
          course_id: 4053,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 3,
          meeting_index: 3,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3328,
          faculty_name: "Sabar Hasan",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 601",
          course_id: 4053,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 4,
          meeting_index: 4,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3328,
          faculty_name: "Sabar Hasan",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 601",
          course_id: 4053,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 5,
          meeting_index: 5,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3328,
          faculty_name: "Sabar Hasan",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 603",
          course_id: 4055,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 6,
          meeting_index: 1,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3325,
          faculty_name: "Mercedita Floro",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 603",
          course_id: 4055,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 7,
          meeting_index: 2,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3325,
          faculty_name: "Mercedita Floro",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 603",
          course_id: 4055,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 8,
          meeting_index: 3,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3325,
          faculty_name: "Mercedita Floro",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 603",
          course_id: 4055,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 9,
          meeting_index: 4,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3325,
          faculty_name: "Mercedita Floro",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 603",
          course_id: 4055,
          program_id: 183,
          program_name: "Master in  Science Teaching  Major in General Science",
          program_code: "MSTGENSCI",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 10,
          meeting_index: 5,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 24,
          room_name: "AB 2-4",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 20,
          schedule_type: "face to face",
          faculty_id: 3325,
          faculty_name: "Mercedita Floro",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 470,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "STAT 601",
          course_id: 4067,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 1,
          meeting_index: 1,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 10,
          schedule_type: "face to face",
          faculty_id: 3330,
          faculty_name: "Ronald Decano",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 470,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "STAT 601",
          course_id: 4067,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 2,
          meeting_index: 2,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 10,
          schedule_type: "face to face",
          faculty_id: 3330,
          faculty_name: "Ronald Decano",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 470,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "STAT 601",
          course_id: 4067,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 3,
          meeting_index: 3,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 10,
          schedule_type: "face to face",
          faculty_id: 3330,
          faculty_name: "Ronald Decano",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 470,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "STAT 601",
          course_id: 4067,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 4,
          meeting_index: 4,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 10,
          schedule_type: "face to face",
          faculty_id: 3330,
          faculty_name: "Ronald Decano",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 470,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "STAT 601",
          course_id: 4067,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 5,
          meeting_index: 5,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 10,
          schedule_type: "face to face",
          faculty_id: 3330,
          faculty_name: "Ronald Decano",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 603",
          course_id: 4073,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 1,
          meeting_index: 1,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 26,
          room_name: "AB 2-6",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 603",
          course_id: 4073,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 2,
          meeting_index: 2,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 26,
          room_name: "AB 2-6",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 603",
          course_id: 4073,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 3,
          meeting_index: 3,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 26,
          room_name: "AB 2-6",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 603",
          course_id: 4073,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 4,
          meeting_index: 4,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 26,
          room_name: "AB 2-6",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 603",
          course_id: 4073,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 5,
          meeting_index: 5,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 26,
          room_name: "AB 2-6",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 604",
          course_id: 4074,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 6,
          meeting_index: 1,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 604",
          course_id: 4074,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 7,
          meeting_index: 2,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 604",
          course_id: 4074,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 8,
          meeting_index: 3,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 604",
          course_id: 4074,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 9,
          meeting_index: 4,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
        {
          class_id: 471,
          set_name: "2nd Year - A",
          course_level: 2,
          course_code: "MABE E 604",
          course_id: 4074,
          program_id: 174,
          program_name: "Master of Arts in Basic Education",
          program_code: "MABE",
          institute_id: 67,
          type: "Lecture",
          day: "Saturday",
          week_number: 10,
          meeting_index: 5,
          meetings_total: 5,
          start_hour: 8,
          duration: 9,
          time_slot: "8:00 AM - 5:00 PM",
          lunch_break: "12:00 PM - 1:00 PM",
          counted_hours: 8,
          course_total_hours: 40,
          room_id: 25,
          room_name: "AB 2-5",
          room_type: "Lecture",
          room_capacity: 40,
          class_size: 12,
          schedule_type: "face to face",
          faculty_id: 3197,
          faculty_name: "Leonida Piorac",
          employment_type: "Permanent",
          college_branch_id: 1,
          faculty_load_unit: "18.00",
        },
      ],
    };
  },

  computed: {
    filteredScheduleGroups() {
      const query = this.searchQuery.trim().toLowerCase();

      return this.scheduleGroups
        .filter((group) => {
          return (
            this.selectedYear === "all" || group.year === this.selectedYear
          );
        })
        .map((group) => {
          const courses = group.courses.filter((course) => {
            const meeting = course.meetings[0] || {};

            const searchable = [
              course.courseNo,
              course.description,
              course.type,
              meeting.faculty_name,
              meeting.room_name,
              meeting.program_name,
              meeting.program_code,
              meeting.set_name,
            ]
              .filter(Boolean)
              .join(" ")
              .toLowerCase();

            return searchable.includes(query);
          });

          return {
            ...group,
            courses,
          };
        })
        .filter((group) => group.courses.length > 0);
    },

    semesterLabel() {
      return Number(this.semester) === 1 ? "First Semester" : "Second Semester";
    },

    calendarYear() {
      return Number(this.academicYear.split("-")[Number(this.semester) - 1]);
    },

    months() {
      return Array.from({ length: 11 }, (_, monthIndex) => {
        const dates = [];
        const daysInMonth = new Date(
          this.calendarYear,
          monthIndex + 1,
          0,
        ).getDate();

        for (let day = 1; day <= daysInMonth; day++) {
          const date = new Date(this.calendarYear, monthIndex, day);

          // Display Saturday only
          if (date.getDay() === 6) {
            dates.push({
              day,
              date,
              key: this.formatDate(date),
              fullDate: date.toLocaleDateString("en-US", {
                month: "long",
                day: "numeric",
                year: "numeric",
                weekday: "long",
              }),
            });
          }
        }

        return {
          name: new Date(this.calendarYear, monthIndex, 1)
            .toLocaleString("en-US", {
              month: "long",
            })
            .toUpperCase(),
          dates,
        };
      });
    },

    dateColumns() {
      return this.months.flatMap((month) => month.dates);
    },

    normalizedMeetings() {
      // Prevent displaying schedules before authentication is resolved.
      if (!this.user) return [];

      const role = String(this.user.role || "").toLowerCase();

      const isAdmin = role === "admin";

      return this.schedule_meetings
        .filter((meeting) => {
          // Admin can view all schedules.
          if (isAdmin) return true;

          // Other users can only view their own institute and program.
          return (
            String(meeting.institute_id) === String(this.user.institute_id) &&
            String(meeting.program_id) === String(this.user.program_id)
          );
        })
        .map((meeting) => {
          const date = this.getMeetingDate(meeting);

          return {
            ...meeting,
            scheduleDate: date,
            scheduleDateKey: date ? this.formatDate(date) : null,
          };
        })
        .filter((meeting) => meeting.scheduleDateKey);
    },

    scheduleGroups() {
      const grouped = {};

      this.normalizedMeetings.forEach((meeting) => {
        const level = Number(meeting.course_level) || 0;

        const year = level
          ? `${level}${this.ordinalSuffix(level)} Year`
          : "Uncategorized";

        const key = `${meeting.course_id}-${meeting.type}`;

        if (!grouped[year]) {
          grouped[year] = {
            level,
            courses: {},
          };
        }

        if (!grouped[year].courses[key]) {
          const colorIndex = Object.values(grouped).reduce(
            (total, group) => total + Object.keys(group.courses).length,
            0,
          );

          grouped[year].courses[key] = {
            course_id: meeting.course_id,
            courseNo: meeting.course_code,
            description: meeting.course_title || meeting.course_code,
            room: meeting.room_name,
            faculty: meeting.faculty_name,
            color: this.colors[colorIndex % this.colors.length],
            type: meeting.type,
            meetings: [],
          };
        }

        grouped[year].courses[key].meetings.push(meeting);
      });

      return Object.entries(grouped)
        .map(([year, group]) => ({
          year,
          level: group.level,
          courses: Object.values(group.courses),
        }))
        .sort((a, b) => a.level - b.level);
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

  methods: {
    async fetchSchoolYears() {
      try {
        const res = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/school-year/get-school-years",
        );
        this.schoolYears = res.data.map((y) => ({ ...y }));
      } catch (err) {
        console.error("Failed to fetch school years:", err);
      }
    },
    async openGenerateConfirmation() {
      // Use the school year received from EventBus
      if (!this.activeSchoolYear) {
        await this.fetchSchoolYears();
        this.activeSchoolYear = this.latestActiveSchoolYear;
      }

      if (!this.activeSchoolYear) {
        toast.error("No active school year found.");
        return;
      }

      this.showConfirmationGenerateSchedule = true;
    },
    async fetchCourses() {
      this.loading = true;
      this.error = null;

      try {
        const { data } = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/courses/get-courses",
        );

        this.courses = data;

        const courseMap = new Map(
          data.map((course) => [
            String(course.course_id),
            course.course_title || course.course_name || course.title,
          ]),
        );

        this.schedule_meetings = this.schedule_meetings.map((meeting) => ({
          ...meeting,
          course_title:
            courseMap.get(String(meeting.course_id)) || meeting.course_code,
        }));

        console.log(
          "Updated Meetings:",
          this.schedule_meetings.map((meeting) => ({
            course_id: meeting.course_id,
            course_code: meeting.course_code,
            course_title: meeting.course_title,
          })),
        );
      } catch (err) {
        this.error = err.message || "Failed to fetch courses";
        console.error(err);
      } finally {
        this.loading = false;
      }
    },
    async fetchUser() {
      try {
        const { data } = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/auth/me",
          {
            withCredentials: true,
          },
        );

        this.user = data;
      } catch (error) {
        console.error("Failed to fetch logged-in user:", error);
        this.user = null;
      }
    },

    formatMeetingDate(date) {
      if (!date) return "N/A";

      return date.toLocaleDateString("en-US", {
        month: "short",
        day: "numeric",
      });
    },
    formatDate(date) {
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, "0");
      const day = String(date.getDate()).padStart(2, "0");

      return `${year}-${month}-${day}`;
    },

    ordinalSuffix(number) {
      const n = Number(number);
      const remainder = n % 100;

      if (remainder >= 11 && remainder <= 13) return "th";

      return { 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th";
    },

    getMeetingDate(meeting) {
      const weekdayMap = {
        Sunday: 0,
        Monday: 1,
        Tuesday: 2,
        Wednesday: 3,
        Thursday: 4,
        Friday: 5,
        Saturday: 6,
      };

      const targetDay = weekdayMap[meeting.day];

      if (targetDay === undefined) return null;

      const startDate = new Date(`${this.semesterStartDate}T00:00:00`);

      // First occurrence of the specified day.
      const firstDate = new Date(startDate);

      const difference = (targetDay - firstDate.getDay() + 7) % 7;

      firstDate.setDate(firstDate.getDate() + difference);

      // Week 1 = first occurrence of the specified day.
      // Week 2 = second occurrence.
      firstDate.setDate(
        firstDate.getDate() + (Number(meeting.week_number) - 1) * 7,
      );

      return firstDate;
    },

    isScheduled(course, date) {
      return course.meetings.some(
        (meeting) => meeting.scheduleDateKey === date.key,
      );
    },

    getScheduleTooltip(course, date) {
      const meeting = course.meetings.find(
        (item) => item.scheduleDateKey === date.key,
      );

      if (!meeting) return "";

      return `${meeting.course_code} | ${meeting.day} | ${date.fullDate} | ${meeting.time_slot} | ${meeting.room_name}`;
    },
  },
  async mounted() {
    await this.fetchUser();
    await this.fetchCourses();
    this.stopEventBus = eventBus.on((newYear) => {
      console.log("EventBus Data:", newYear);

      if (!newYear) return;

      this.activeSchoolYear = newYear;
      this.currentPage = 1;
    });
  },
};
</script>
