<template>
  <div class="min-h-screen w-full space-y-3 bg-slate-50 mt-2">
    <div
      class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between"
    >
      <div>
        <h1 class="px-1 text-sm font-semibold tracking-wide text-slate-800">
          DNLI Class Schedule
        </h1>
        <p class="px-1 pt-1 text-xs text-slate-500">
          Weekend classes organized by month and section
        </p>
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <select
          v-model="selectedMonth"
          class="dropdown-input w-full rounded-xl border border-gray-200 shadow-none outline-none sm:w-44"
        >
          <option value="all">All Months</option>
          <option
            v-for="month in availableMonths"
            :key="month.key"
            :value="month.key"
          >
            {{ month.label }}
          </option>
        </select>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search course, section, faculty, room..."
          class="dropdown-input w-full rounded-xl border border-gray-200 shadow-none outline-none focus:border-blue-400 sm:w-72"
        />
      </div>
    </div>

    <div
      class="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-white px-4 py-3"
    >
      <div class="flex items-center gap-2">
        <div
          class="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-50 text-emerald-700"
        >
          <icon name="calendar" />
        </div>
        <div>
          <p class="text-xs font-semibold text-slate-800">{{ academicYear }}</p>
          <p class="text-[10px] text-slate-500">{{ semesterLabel }}</p>
        </div>
      </div>
      <div class="text-right">
        <p class="text-lg font-bold text-emerald-700">{{ totalSections }}</p>
        <p class="text-[10px] uppercase tracking-wide text-slate-400">
          Sections
        </p>
      </div>
    </div>

    <div
      v-if="loading"
      class="rounded-xl border border-slate-200 bg-white px-6 py-12 text-center"
    >
      <p class="text-sm font-medium text-slate-600">
        Loading DNLI schedules...
      </p>
    </div>

    <div
      v-else-if="filteredMonthGroups.length"
      class="h-[70vh] w-full space-y-7 overflow-y-auto overflow-x-hidden pr-1"
    >
      <section
        v-for="month in filteredMonthGroups"
        :key="month.key"
        class="space-y-4"
      >
        <div
          class="flex items-center justify-between border-b border-slate-200 pb-3"
        >
          <div class="flex items-center gap-3">
            <div
              class="flex h-10 w-10 items-center justify-center rounded-xl border border-emerald-100 bg-white text-emerald-700"
            >
              <icon name="calendar-days" />
            </div>
            <div>
              <h2 class="text-base font-bold text-slate-800">
                {{ month.label }}
              </h2>
              <p class="mt-0.5 text-xs text-slate-500">
                DNLI weekend class assignments
              </p>
            </div>
          </div>
          <span class="text-xs font-semibold text-emerald-700"
            >{{ month.sectionCount }}
            {{ month.sectionCount === 1 ? "Section" : "Sections" }}</span
          >
        </div>

        <div class="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <div
            v-for="dayGroup in month.days"
            :key="`${month.key}-${dayGroup.day}`"
            class="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm"
          >
            <div
              class="flex items-center justify-between border-b border-emerald-100 bg-defaultGreen px-4 py-3"
            >
              <div class="flex items-center gap-2">
                <div
                  class="flex h-8 w-8 items-center justify-center rounded-lg bg-white/15 text-white"
                >
                  <icon name="calendar-check" />
                </div>
                <div>
                  <h3 class="text-sm font-semibold text-white">
                    {{ dayGroup.day }}
                  </h3>
                  <p class="text-[10px] text-white/75">
                    {{ dayGroup.sections.length }} sections
                  </p>
                </div>
              </div>
              <span
                class="rounded-full bg-white px-2.5 py-1 text-[10px] font-semibold text-emerald-800"
                >{{ dayGroup.coursesCount }} Courses</span
              >
            </div>

            <div class="space-y-3 p-3">
              <article
                v-for="section in dayGroup.sections"
                :key="`${month.key}-${dayGroup.day}-${section.name}`"
                class="overflow-hidden rounded-lg border border-slate-200"
              >
                <div
                  class="flex flex-wrap items-center justify-between gap-2 bg-slate-50 px-3 py-2.5"
                >
                  <div>
                    <p
                      class="text-[9px] font-bold uppercase tracking-wider text-slate-400"
                    >
                      Course Section
                    </p>
                    <h4 class="mt-0.5 text-sm font-bold text-slate-800">
                      {{ section.name }}
                    </h4>
                  </div>
                  <span
                    class="rounded-full border border-emerald-100 bg-white px-2.5 py-1 text-[10px] font-semibold text-emerald-700"
                    >{{ section.courses.length }}
                    {{
                      section.courses.length === 1 ? "Course" : "Courses"
                    }}</span
                  >
                </div>

                <div class="divide-y divide-slate-100">
                  <div
                    v-for="course in section.courses"
                    :key="`${course.course_id}-${course.type}`"
                    class="p-3"
                  >
                    <div
                      class="flex flex-wrap items-start justify-between gap-2"
                    >
                      <div class="min-w-0">
                        <div class="flex flex-wrap items-center gap-2">
                          <h5
                            class="text-xs font-bold tracking-wide text-slate-800"
                          >
                            {{ course.course_code }}
                          </h5>
                          <span
                            class="rounded-full px-2 py-0.5 text-[9px] font-bold"
                            :class="
                              course.type === 'Laboratory'
                                ? 'bg-blue-50 text-blue-700'
                                : 'bg-emerald-50 text-emerald-700'
                            "
                            >{{ course.type || "Lecture" }}</span
                          >
                        </div>
                        <p class="mt-1 text-xs leading-relaxed text-slate-600">
                          {{ course.course_title || course.course_code }}
                        </p>
                      </div>
                      <span
                        class="rounded-full border border-slate-200 bg-white px-2 py-1 text-[9px] font-medium text-slate-500"
                        >{{ course.meetings.length }}
                        {{
                          course.meetings.length === 1 ? "Meeting" : "Meetings"
                        }}</span
                      >
                    </div>
                    <div class="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
                      <div class="flex min-w-0 items-start gap-2">
                        <icon name="user" class="mt-0.5 text-slate-400" />
                        <div class="min-w-0">
                          <p
                            class="text-[9px] font-semibold uppercase tracking-wide text-slate-400"
                          >
                            Faculty
                          </p>
                          <p
                            class="truncate text-[11px] font-medium text-slate-700"
                          >
                            {{
                              course.meetings[0]?.faculty_name || "Not assigned"
                            }}
                          </p>
                        </div>
                      </div>
                      <div class="flex min-w-0 items-start gap-2">
                        <icon name="map-pin" class="mt-0.5 text-slate-400" />
                        <div class="min-w-0">
                          <p
                            class="text-[9px] font-semibold uppercase tracking-wide text-slate-400"
                          >
                            Room
                          </p>
                          <p
                            class="truncate text-[11px] font-medium text-slate-700"
                          >
                            {{
                              course.meetings[0]?.room_name || "Not assigned"
                            }}
                          </p>
                        </div>
                      </div>
                      <div class="flex min-w-0 items-start gap-2">
                        <icon name="clock" class="mt-0.5 text-slate-400" />
                        <div class="min-w-0">
                          <p
                            class="text-[9px] font-semibold uppercase tracking-wide text-slate-400"
                          >
                            Time
                          </p>
                          <p class="text-[11px] font-medium text-slate-700">
                            {{ course.meetings[0]?.time_slot || "N/A" }}
                          </p>
                        </div>
                      </div>
                      <div class="flex min-w-0 items-start gap-2">
                        <icon name="users" class="mt-0.5 text-slate-400" />
                        <div class="min-w-0">
                          <p
                            class="text-[9px] font-semibold uppercase tracking-wide text-slate-400"
                          >
                            Class Size
                          </p>
                          <p class="text-[11px] font-medium text-slate-700">
                            {{ course.meetings[0]?.class_size ?? "N/A" }}
                          </p>
                        </div>
                      </div>
                    </div>
                    <div class="mt-3 flex flex-wrap gap-2">
                      <div
                        v-for="meeting in course.meetings"
                        :key="`${meeting.meeting_index}-${meeting.week_number}-${meeting.scheduleDateKey}`"
                        class="rounded-md border border-slate-200 bg-slate-50 px-2.5 py-2"
                      >
                        <p
                          class="text-[9px] font-bold uppercase tracking-wide text-emerald-700"
                        >
                          {{ formatMeetingDate(meeting.scheduleDate) }}
                        </p>
                        <p class="mt-0.5 text-[10px] text-slate-500">
                          Week {{ meeting.week_number }} ·
                          {{ meeting.time_slot || "Time TBA" }}
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              </article>
            </div>
          </div>
        </div>
      </section>
    </div>

    <div
      v-else
      class="rounded-xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center"
    >
      <div
        class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400"
      >
        <icon name="search" />
      </div>
      <h3 class="mt-4 text-sm font-bold text-slate-800">
        No DNLI schedules found
      </h3>
      <p class="mt-1 text-xs text-slate-500">
        No DNLI weekend classes match the selected academic period or search
        keyword.
      </p>
    </div>

    <div
      class="flex flex-col gap-2 border-t border-slate-200 pt-4 sm:flex-row sm:justify-between"
    >
      <p class="text-xs text-slate-400">DNLI Weekend Class Schedule</p>
      <p class="text-xs font-medium text-slate-500">
        SY {{ academicYear }} · {{ semesterLabel }}
      </p>
    </div>
  </div>
</template>

<script>
import axios from "axios";
import icon from "@/assets/icon.vue";
import { eventBus } from "@/bus/event-bus";
import { mapState, mapActions } from "pinia";
import { useFetchDataStore } from "@/store/fetch-data-store";

export default {
  name: "tableDNLIScheduled",
  components: { icon },
  data() {
    return {
      user: null,
      coursesCatalog: [],
      loading: false,
      searchQuery: "",
      selectedMonth: "all",
      academicYear: "2026-2027",
      semester: 2,
      activeSchoolYear: null,
      stopEventBus: null,
    };
  },
  computed: {
    ...mapState(useFetchDataStore, ["final_special_schedules"]),
    isAdmin() {
      return (
        String(this.user?.role || "")
          .trim()
          .toLowerCase() === "admin"
      );
    },
    semesterLabel() {
      return Number(this.semester) === 1 ? "First Semester" : "Second Semester";
    },
    calendarYear() {
      const years = String(this.academicYear || "").split("-");
      const index = Number(this.semester) === 1 ? 0 : 1;
      return Number(years[index]) || new Date().getFullYear();
    },
    semesterStartDate() {
      return `${this.calendarYear}-01-01`;
    },
    dnliMeetings() {
      const records = Array.isArray(this.final_special_schedules)
        ? this.final_special_schedules
        : [];
      const courseMap = new Map(
        this.coursesCatalog.map((course) => [
          String(course.course_id),
          course.course_title || course.course_name || course.title,
        ]),
      );
      return records
        .filter((meeting) => {
          // DNLI only: MASTERAL and every other program category are excluded.
          if (
            String(meeting.program_category || "")
              .trim()
              .toUpperCase() !== "DNLI"
          )
            return false;
          if (this.activeSchoolYear) {
            const activeYear =
              this.activeSchoolYear.school_year_name ||
              this.activeSchoolYear.school_year;
            const activeSemester = this.activeSchoolYear.semester;
            if (
              activeYear &&
              String(meeting.school_year).trim() !== String(activeYear).trim()
            )
              return false;
            if (
              activeSemester != null &&
              Number(meeting.semester) !== Number(activeSemester)
            )
              return false;
          }
          return ["Saturday", "Sunday"].includes(meeting.day);
        })
        .map((meeting) => ({
          ...meeting,
          course_title:
            courseMap.get(String(meeting.course_id)) ||
            meeting.course_title ||
            meeting.course_code,
        }));
    },
    normalizedMeetings() {
      if (!this.user) return [];
      return this.dnliMeetings
        .filter(
          (meeting) =>
            this.isAdmin ||
            (String(meeting.institute_id) === String(this.user.institute_id) &&
              String(meeting.program_id) === String(this.user.program_id)),
        )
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
    availableMonths() {
      const months = new Map();
      this.normalizedMeetings.forEach((meeting) => {
        const date = meeting.scheduleDate;
        const key = `${date.getFullYear()}-${String(
          date.getMonth() + 1,
        ).padStart(2, "0")}`;
        if (!months.has(key))
          months.set(key, {
            key,
            label: date.toLocaleDateString("en-US", {
              month: "long",
              year: "numeric",
            }),
            timestamp: new Date(
              date.getFullYear(),
              date.getMonth(),
              1,
            ).getTime(),
          });
      });
      return Array.from(months.values()).sort(
        (a, b) => a.timestamp - b.timestamp,
      );
    },
    monthlyGroups() {
      const query = this.searchQuery.trim().toLowerCase();
      const monthMap = new Map();
      this.normalizedMeetings.forEach((meeting) => {
        const date = meeting.scheduleDate;
        const monthKey = `${date.getFullYear()}-${String(
          date.getMonth() + 1,
        ).padStart(2, "0")}`;
        const searchable = [
          meeting.course_code,
          meeting.course_title,
          meeting.set_name,
          meeting.faculty_name,
          meeting.room_name,
          meeting.program_code,
          meeting.program_name,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        if (query && !searchable.includes(query)) return;

        if (!monthMap.has(monthKey))
          monthMap.set(monthKey, {
            key: monthKey,
            label: date.toLocaleDateString("en-US", {
              month: "long",
              year: "numeric",
            }),
            dayMap: new Map(),
          });
        const month = monthMap.get(monthKey);
        if (!month.dayMap.has(meeting.day))
          month.dayMap.set(meeting.day, {
            day: meeting.day,
            sectionMap: new Map(),
          });
        const dayGroup = month.dayMap.get(meeting.day);
        const sectionName = String(
          meeting.set_name || "Unassigned Section",
        ).trim();
        if (!dayGroup.sectionMap.has(sectionName))
          dayGroup.sectionMap.set(sectionName, {
            name: sectionName,
            courseMap: new Map(),
          });
        const section = dayGroup.sectionMap.get(sectionName);
        const courseKey = `${meeting.course_id}-${meeting.type || "Lecture"}`;
        if (!section.courseMap.has(courseKey))
          section.courseMap.set(courseKey, {
            course_id: meeting.course_id,
            course_code: meeting.course_code,
            course_title: meeting.course_title,
            type: meeting.type || "Lecture",
            meetings: [],
          });
        section.courseMap.get(courseKey).meetings.push(meeting);
      });

      return Array.from(monthMap.values())
        .map((month) => {
          const days = Array.from(month.dayMap.values())
            .sort(
              (a, b) =>
                ["Saturday", "Sunday"].indexOf(a.day) -
                ["Saturday", "Sunday"].indexOf(b.day),
            )
            .map((day) => {
              const sections = Array.from(day.sectionMap.values())
                .map((section) => ({
                  name: section.name,
                  courses: Array.from(section.courseMap.values()).map(
                    (course) => ({
                      ...course,
                      meetings: course.meetings.sort(
                        (a, b) => a.scheduleDate - b.scheduleDate,
                      ),
                    }),
                  ),
                }))
                .sort((a, b) => a.name.localeCompare(b.name));
              return {
                day: day.day,
                sections,
                coursesCount: sections.reduce(
                  (total, section) => total + section.courses.length,
                  0,
                ),
              };
            });
          return {
            key: month.key,
            label: month.label,
            days,
            sectionCount: days.reduce(
              (total, day) => total + day.sections.length,
              0,
            ),
          };
        })
        .sort((a, b) => a.key.localeCompare(b.key));
    },
    filteredMonthGroups() {
      return this.monthlyGroups.filter(
        (month) =>
          this.selectedMonth === "all" || month.key === this.selectedMonth,
      );
    },
    totalSections() {
      return this.monthlyGroups.reduce(
        (total, month) => total + month.sectionCount,
        0,
      );
    },
  },
  methods: {
    ...mapActions(useFetchDataStore, ["fetchFinalSpecialSchedules"]),
    async fetchUser() {
      try {
        const { data } = await axios.get(
          `${process.env.VUE_APP_API_BASE_URL}/auth/me`,
          { withCredentials: true },
        );
        this.user = data;
      } catch (error) {
        console.error("Failed to fetch logged-in user:", error);
        this.user = null;
      }
    },
    async fetchCourses() {
      try {
        const { data } = await axios.get(
          `${process.env.VUE_APP_API_BASE_URL}/courses/get-courses`,
        );
        this.coursesCatalog = Array.isArray(data) ? data : [];
      } catch (error) {
        console.error("Failed to fetch courses:", error);
      }
    },
    async loadSchedules() {
      this.loading = true;
      try {
        await this.fetchFinalSpecialSchedules();
      } catch (error) {
        console.error("Failed to fetch DNLI schedules:", error);
      } finally {
        this.loading = false;
      }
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
      const firstDate = new Date(startDate);
      const difference = (targetDay - firstDate.getDay() + 7) % 7;
      firstDate.setDate(firstDate.getDate() + difference);
      firstDate.setDate(
        firstDate.getDate() +
          (Math.max(1, Number(meeting.week_number) || 1) - 1) * 7,
      );
      return firstDate;
    },
    formatDate(date) {
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, "0");
      const day = String(date.getDate()).padStart(2, "0");
      return `${year}-${month}-${day}`;
    },
    formatMeetingDate(date) {
      if (!date) return "N/A";
      return date.toLocaleDateString("en-US", {
        month: "short",
        day: "numeric",
      });
    },
  },
  async mounted() {
    await this.fetchUser();
    await this.fetchCourses();
    this.activeSchoolYear = eventBus.data ? { ...eventBus.data } : null;
    if (this.activeSchoolYear) {
      this.academicYear =
        this.activeSchoolYear.school_year_name ||
        this.activeSchoolYear.school_year ||
        this.academicYear;
      this.semester = Number(this.activeSchoolYear.semester) || this.semester;
    }
    await this.loadSchedules();
    this.stopEventBus = eventBus.on(async (newYear) => {
      if (!newYear) return;
      this.activeSchoolYear = { ...newYear };
      this.academicYear =
        newYear.school_year_name || newYear.school_year || this.academicYear;
      this.semester = Number(newYear.semester) || this.semester;
      this.selectedMonth = "all";
      this.searchQuery = "";
      await this.loadSchedules();
    });
  },
  beforeUnmount() {
    if (typeof this.stopEventBus === "function") {
      this.stopEventBus();
      this.stopEventBus = null;
    }
  },
};
</script>
