<template>
  <div class="min-h-screen w-full space-y-6 bg-slate-50">
    <!-- Filters -->
    <div class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div
        class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between"
      >
        <div>
          <h3 class="text-sm font-bold text-slate-800">Scheduled Courses</h3>
          <p class="mt-1 text-xs text-slate-500">
            Browse course assignments and their meeting schedules
          </p>
        </div>

        <div class="flex flex-col gap-2 sm:flex-row">
          <select
            v-model="selectedYear"
            class="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
          >
            <option value="all">All Year Levels</option>
            <option
              v-for="group in scheduleGroups"
              :key="group.year"
              :value="group.year"
            >
              {{ group.year }}
            </option>
          </select>

          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search course, faculty, program..."
            class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100 sm:w-72"
          />
        </div>
      </div>
    </div>

    <!-- Course Cards -->
    <div v-if="filteredScheduleGroups.length" class="space-y-7">
      <section
        v-for="group in filteredScheduleGroups"
        :key="group.year"
        class="space-y-3"
      >
        <!-- Year Level Heading -->
        <div
          class="flex items-center justify-between border-b border-slate-200 pb-3"
        >
          <div class="flex items-center gap-3">
            <div
              class="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-100 text-sm font-bold text-blue-700"
            >
              {{ group.courses.length }}
            </div>

            <div>
              <h3 class="text-base font-bold text-slate-800">
                {{ group.year }}
              </h3>
              <p class="text-xs text-slate-500">Course offerings</p>
            </div>
          </div>

          <span class="text-xs font-medium text-slate-500">
            {{ group.courses.length }} courses
          </span>
        </div>

        <!-- Cards Grid -->
        <div class="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <article
            v-for="course in group.courses"
            :key="course.course_id + '-' + course.type"
            class="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm transition hover:border-blue-200 hover:shadow-md"
          >
            <!-- Card Header -->
            <div
              class="flex items-start justify-between gap-3 border-b border-slate-100 p-4"
            >
              <div class="flex min-w-0 items-start gap-3">
                <div
                  class="mt-0.5 h-10 w-1 shrink-0 rounded-full"
                  :style="{ backgroundColor: course.color }"
                ></div>

                <div class="min-w-0">
                  <div class="flex flex-wrap items-center gap-2">
                    <h4 class="text-sm font-bold text-blue-700">
                      {{ course.courseNo }}
                    </h4>

                    <span
                      class="rounded-md px-2 py-0.5 text-[10px] font-semibold"
                      :class="
                        course.type === 'Laboratory'
                          ? 'bg-violet-50 text-violet-700'
                          : 'bg-blue-50 text-blue-700'
                      "
                    >
                      {{ course.type }}
                    </span>
                  </div>

                  <p
                    class="mt-1 text-sm font-semibold leading-relaxed text-slate-800"
                  >
                    {{ course.description }}
                  </p>

                  <p class="mt-1 text-xs text-slate-500">
                    {{ course.meetings[0]?.program_code || "Graduate Program" }}
                    <span v-if="course.meetings[0]?.set_name">
                      · {{ course.meetings[0].set_name }}
                    </span>
                  </p>
                </div>
              </div>

              <span
                class="shrink-0 rounded-md bg-emerald-50 px-2 py-1 text-[10px] font-semibold text-emerald-700"
              >
                Scheduled
              </span>
            </div>

            <!-- Faculty and Room -->
            <div
              class="grid grid-cols-1 gap-3 border-b border-slate-100 bg-slate-50/70 p-4 sm:grid-cols-2"
            >
              <div>
                <p
                  class="text-[10px] font-semibold uppercase tracking-wider text-slate-400"
                >
                  Assigned Faculty
                </p>
                <p class="mt-1 text-sm font-semibold text-slate-800">
                  {{ course.meetings[0]?.faculty_name || "Not assigned" }}
                </p>
              </div>

              <div>
                <p
                  class="text-[10px] font-semibold uppercase tracking-wider text-slate-400"
                >
                  Assigned Room
                </p>
                <p class="mt-1 text-sm font-semibold text-slate-800">
                  {{ course.meetings[0]?.room_name || "Not assigned" }}
                </p>
              </div>

              <div>
                <p
                  class="text-[10px] font-semibold uppercase tracking-wider text-slate-400"
                >
                  Class Schedule
                </p>
                <p class="mt-1 text-sm font-semibold text-slate-800">
                  {{ course.meetings[0]?.day || "N/A" }}
                </p>
                <p class="text-xs text-slate-500">
                  {{ course.meetings[0]?.time_slot || "N/A" }}
                </p>
              </div>

              <div>
                <p
                  class="text-[10px] font-semibold uppercase tracking-wider text-slate-400"
                >
                  Class Size
                </p>
                <p class="mt-1 text-sm font-semibold text-slate-800">
                  {{ course.meetings[0]?.class_size ?? "N/A" }} students
                </p>
              </div>
            </div>

            <!-- Meeting Dates -->
            <div class="p-4">
              <div class="mb-3 flex items-center justify-between">
                <div>
                  <h5 class="text-xs font-bold text-slate-700">
                    Meeting Schedule
                  </h5>
                  <p class="mt-0.5 text-[11px] text-slate-400">
                    Scheduled class dates
                  </p>
                </div>

                <span
                  class="rounded-md bg-slate-100 px-2 py-1 text-[10px] font-semibold text-slate-600"
                >
                  {{ course.meetings.length }} Meetings
                </span>
              </div>

              <div class="flex flex-wrap gap-2">
                <div
                  v-for="meeting in course.meetings"
                  :key="meeting.meeting_index + '-' + meeting.week_number"
                  class="min-w-[88px] rounded-lg border border-slate-200 bg-white px-3 py-2"
                >
                  <p class="text-[10px] font-semibold text-slate-400">
                    Week {{ meeting.week_number }}
                  </p>
                  <p class="mt-1 text-xs font-bold text-slate-800">
                    {{ formatMeetingDate(meeting.scheduleDate) }}
                  </p>
                  <p class="mt-0.5 text-[10px] text-slate-500">
                    {{ meeting.day }}
                  </p>
                </div>
              </div>

              <!-- Course Hours -->
              <div
                class="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3"
              >
                <div class="flex items-center gap-4">
                  <div>
                    <p class="text-[10px] text-slate-400">Total Hours</p>
                    <p class="text-xs font-bold text-slate-700">
                      {{ course.meetings[0]?.course_total_hours || 0 }} hrs
                    </p>
                  </div>

                  <div>
                    <p class="text-[10px] text-slate-400">Hours / Meeting</p>
                    <p class="text-xs font-bold text-slate-700">
                      {{ course.meetings[0]?.counted_hours || 0 }} hrs
                    </p>
                  </div>
                </div>

                <span
                  class="text-[10px] font-medium uppercase tracking-wide text-slate-400"
                >
                  {{ course.meetings[0]?.schedule_type || "Face to Face" }}
                </span>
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
</template>

<script>
export default {
  name: "tableGraduateScheduled",

  data() {
    return {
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
          class_id: 468,
          set_name: "1st Year - A",
          course_level: 1,
          course_code: "FCSCI 601",
          course_id: 4053,
          program_id: 173,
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
          program_id: 173,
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
          program_id: 173,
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
          program_id: 173,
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
          program_id: 173,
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
          program_id: 173,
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
          program_id: 173,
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
          program_id: 173,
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
          program_id: 173,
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
          program_id: 173,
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
      return this.schedule_meetings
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
        const year = `${meeting.course_level}${this.ordinalSuffix(
          meeting.course_level,
        )} Year`;
        const key = `${meeting.course_id}-${meeting.type}`;

        if (!grouped[year]) grouped[year] = {};

        if (!grouped[year][key]) {
          const colorIndex = Object.keys(grouped).reduce(
            (total, group) => total + Object.keys(grouped[group]).length,
            0,
          );

          grouped[year][key] = {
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

        grouped[year][key].meetings.push(meeting);
      });

      return Object.entries(grouped).map(([year, courses]) => ({
        year,
        courses: Object.values(courses),
      }));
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
};
</script>

<style scoped>
@media print {
  @page {
    size: portrait;
    margin: 10mm;
  }

  body {
    background: white !important;
  }

  .bg-slate-50 {
    background: white !important;
  }

  button,
  input,
  select {
    display: none !important;
  }

  article {
    break-inside: avoid;
    page-break-inside: avoid;
    box-shadow: none !important;
  }

  section {
    break-inside: auto;
  }

  .shadow-sm {
    box-shadow: none !important;
  }

  * {
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }
}
</style>
