<template>
  <div
    v-if="show"
    class="fixed inset-0 z-[9998] flex items-center justify-center bg-black/50 px-4 py-5"
    @click.self="$emit('close')"
  >
    <div
      class="w-full max-w-4xl overflow-hidden rounded-xl bg-white shadow-2xl"
    >
      <!-- HEADER -->
      <div
        class="flex items-center justify-between border-b border-gray-100 px-5 py-4"
      >
        <div>
          <h2 class="text-base font-semibold text-gray-800">
            Assign Special Meeting
          </h2>
          <p class="mt-1 text-xs text-gray-500">
            Complete the meeting schedule, faculty, and room assignment.
          </p>
        </div>

        <button
          type="button"
          class="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-700"
          @click="$emit('close')"
        >
          ✕
        </button>
      </div>

      <!-- MEETING DETAILS -->
      <div
        v-if="meeting"
        class="grid grid-cols-2 gap-3 border-b border-gray-100 bg-gray-50 px-5 py-4 sm:grid-cols-3"
      >
        <div>
          <p class="field-label">Course</p>
          <p class="field-value">{{ meeting.course_code || "-" }}</p>
        </div>

        <div>
          <p class="field-label">Section</p>
          <p class="field-value">
            {{ sectionName || meeting.set_name || "-" }}
          </p>
        </div>

        <div>
          <p class="field-label">Program</p>
          <p class="field-value">
            {{ meeting.program_code || meeting.program_name || "-" }}
          </p>
        </div>

        <div>
          <p class="field-label">Course Level</p>
          <p class="field-value">{{ meeting.course_level ?? "-" }}</p>
        </div>

        <div>
          <p class="field-label">School Year</p>
          <p class="field-value">{{ meeting.school_year || "-" }}</p>
        </div>

        <div>
          <p class="field-label">Semester</p>
          <p class="field-value">{{ semesterLabel(meeting.semester) }}</p>
        </div>
      </div>

      <!-- BODY -->
      <div class="max-h-[65vh] space-y-6 overflow-y-auto px-5 py-5">
        <div v-if="loadingData" class="py-10 text-center text-sm text-gray-500">
          Loading rooms and faculty...
        </div>

        <template v-else>
          <!-- ROOM SELECTION -->
          <section>
            <div class="mb-3 flex items-center justify-between">
              <div>
                <h3 class="text-sm font-semibold text-gray-800">
                  Room Assignment
                </h3>
                <p class="text-xs text-gray-500">
                  Search for a room or select one from the room map.
                </p>
              </div>

              <span class="text-xs text-gray-400">
                {{ rooms.length }} room(s)
              </span>
            </div>

            <div class="flex flex-col gap-2 sm:flex-row">
              <div class="relative flex-1">
                <input
                  v-model="searchRoom"
                  type="text"
                  class="field-input"
                  placeholder="Search room name..."
                  @focus="showRoomOptions = true"
                  @input="showRoomOptions = true"
                />

                <div
                  v-if="showRoomOptions && filteredRooms.length"
                  class="absolute z-20 mt-1 max-h-52 w-full overflow-y-auto rounded-lg border border-gray-200 bg-white shadow-lg"
                >
                  <button
                    v-for="room in filteredRooms"
                    :key="room.room_id"
                    type="button"
                    class="flex w-full items-center justify-between border-b border-gray-100 px-3 py-3 text-left last:border-0"
                    :class="
                      isRoomOccupied(room.room_id)
                        ? 'cursor-not-allowed bg-red-50 opacity-70'
                        : 'hover:bg-gray-50'
                    "
                    :disabled="isRoomOccupied(room.room_id)"
                    @click="selectRoom(room)"
                  >
                    <div>
                      <p class="text-sm font-semibold text-gray-800">
                        {{ room.room_name }}
                      </p>
                      <p class="mt-1 text-xs text-gray-500">
                        {{ room.room_type }} · Capacity:
                        {{ room.room_capacity }}
                      </p>
                    </div>

                    <span
                      class="text-xs font-semibold"
                      :class="
                        isRoomOccupied(room.room_id)
                          ? 'text-red-600'
                          : 'text-emerald-700'
                      "
                    >
                      {{ isRoomOccupied(room.room_id) ? "Occupied" : "Select" }}
                    </span>
                  </button>
                </div>

                <p
                  v-if="showRoomOptions && searchRoom && !filteredRooms.length"
                  class="absolute z-20 mt-1 w-full rounded-lg border bg-white p-3 text-xs text-gray-500 shadow"
                >
                  No matching room found.
                </p>
              </div>

              <button
                type="button"
                class="shrink-0 rounded-lg border border-emerald-700 px-4 py-2 text-sm font-semibold text-emerald-700 hover:bg-emerald-50"
                @click="openRoomMap"
              >
                View Room Map
              </button>
            </div>

            <!-- SELECTED ROOM -->
            <div
              v-if="selectedRoom"
              class="mt-3 flex items-start justify-between rounded-lg border border-emerald-100 bg-emerald-50 p-3"
            >
              <div>
                <p class="text-sm font-semibold text-emerald-900">
                  {{ selectedRoom.room_name }}
                </p>
                <p class="mt-1 text-xs text-emerald-800">
                  {{ selectedRoom.room_type }} · Capacity:
                  {{ selectedRoom.room_capacity }}
                </p>
                <p class="mt-1 text-xs text-emerald-700">
                  {{ selectedRoom.building?.building_name || "No building" }}
                  ·
                  {{
                    selectedRoom.building?.buildingArea?.collegeBranch
                      ?.college_branch_name || "No branch"
                  }}
                </p>
              </div>

              <button
                type="button"
                class="text-xs font-semibold text-red-600 hover:text-red-700"
                @click="clearRoom"
              >
                Remove
              </button>
            </div>

            <p
              v-if="!rooms.length"
              class="mt-2 rounded-lg bg-gray-50 p-3 text-center text-xs text-gray-500"
            >
              No active rooms found.
            </p>
          </section>

          <!-- FACULTY SELECTION -->
          <section>
            <div class="mb-3 flex items-center justify-between">
              <div>
                <h3 class="text-sm font-semibold text-gray-800">
                  Faculty Assignment
                </h3>
                <p class="text-xs text-gray-500">
                  Select the faculty member assigned to this meeting.
                </p>
              </div>

              <span class="text-xs text-gray-400">
                {{ filteredFaculties.length }} faculty member(s)
              </span>
            </div>

            <input
              v-model="searchFaculty"
              type="text"
              class="field-input mb-3"
              placeholder="Search faculty name..."
            />

            <div
              v-if="filteredFaculties.length"
              class="grid grid-cols-1 gap-2 sm:grid-cols-2"
            >
              <button
                v-for="faculty in filteredFaculties"
                :key="faculty.id"
                type="button"
                class="flex items-center justify-between gap-3 rounded-lg border p-3 text-left transition"
                :class="
                  isSelectedFaculty(faculty)
                    ? 'border-emerald-500 bg-emerald-50'
                    : 'border-gray-200 hover:border-emerald-300 hover:bg-gray-50'
                "
                @click="selectFaculty(faculty)"
              >
                <div class="min-w-0">
                  <p class="truncate text-sm font-semibold text-gray-800">
                    {{ faculty.full_name }}
                  </p>
                  <p class="mt-1 truncate text-xs text-gray-500">
                    {{ faculty.employment_type || "Employment type not set" }}
                  </p>
                  <p class="mt-1 truncate text-xs text-gray-400">
                    {{
                      faculty.program?.program_code ||
                      faculty.program?.program_name ||
                      "No program"
                    }}
                  </p>
                </div>

                <span
                  class="shrink-0 rounded-md px-2 py-1 text-xs font-semibold"
                  :class="
                    isSelectedFaculty(faculty)
                      ? 'bg-emerald-600 text-white'
                      : 'bg-gray-100 text-gray-600'
                  "
                >
                  {{ isSelectedFaculty(faculty) ? "Selected" : "Select" }}
                </span>
              </button>
            </div>

            <div
              v-else
              class="rounded-lg border border-dashed border-gray-300 p-6 text-center"
            >
              <p class="text-sm font-medium text-gray-600">No faculty found</p>
              <p class="mt-1 text-xs text-gray-400">Try another search term.</p>
            </div>

            <!-- SELECTED FACULTY -->
            <div
              v-if="selectedFaculty"
              class="mt-3 rounded-lg border border-blue-100 bg-blue-50 p-3"
            >
              <p class="text-xs font-semibold uppercase text-blue-700">
                Selected Faculty
              </p>
              <p class="mt-1 text-sm font-semibold text-blue-900">
                {{ selectedFaculty.full_name }}
              </p>
              <p class="mt-1 text-xs text-blue-700">
                {{ selectedFaculty.employment_type || "-" }}
              </p>
            </div>
          </section>

          <!-- ASSIGNMENT SUMMARY -->
          <section class="rounded-lg border border-gray-200 p-4">
            <h3 class="mb-3 text-sm font-semibold text-gray-800">
              Assignment Summary
            </h3>

            <div class="grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
              <div>
                <p class="text-gray-400">Day</p>
                <p class="mt-1 font-semibold text-gray-800">
                  {{ form.day || "-" }}
                </p>
              </div>

              <div>
                <p class="text-gray-400">Week</p>
                <p class="mt-1 font-semibold text-gray-800">
                  {{ form.week_number || "-" }}
                </p>
              </div>

              <div>
                <p class="text-gray-400">Meeting</p>
                <p class="mt-1 font-semibold text-gray-800">
                  {{ form.meeting_index || "-" }} /
                  {{ form.meetings_total || "-" }}
                </p>
              </div>

              <div>
                <p class="text-gray-400">Time</p>
                <p class="mt-1 font-semibold text-gray-800">
                  {{ generatedTimeSlot || "-" }}
                </p>
              </div>

              <div>
                <p class="text-gray-400">Faculty</p>
                <p class="mt-1 font-semibold text-gray-800">
                  {{ selectedFaculty?.full_name || "-" }}
                </p>
              </div>

              <div>
                <p class="text-gray-400">Room</p>
                <p class="mt-1 font-semibold text-gray-800">
                  {{ selectedRoom?.room_name || "-" }}
                </p>
              </div>

              <div>
                <p class="text-gray-400">Counted Hours</p>
                <p class="mt-1 font-semibold text-gray-800">
                  {{ form.counted_hours || 0 }}
                </p>
              </div>

              <div>
                <p class="text-gray-400">Schedule Type</p>
                <p class="mt-1 font-semibold text-gray-800">
                  {{ form.schedule_type || "-" }}
                </p>
              </div>
            </div>
          </section>

          <!-- VALIDATION -->
          <div
            v-if="validationError"
            class="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700"
          >
            {{ validationError }}
          </div>
        </template>
      </div>

      <!-- FOOTER -->
      <div
        class="flex items-center justify-between border-t border-gray-100 px-5 py-4"
      >
        <button
          type="button"
          class="rounded-lg border border-gray-200 px-4 py-2 text-sm font-medium text-gray-600 hover:bg-gray-50"
          @click="$emit('close')"
        >
          Cancel
        </button>

        <button
          type="button"
          :disabled="loadingData || !canConfirm"
          class="rounded-lg bg-emerald-700 px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-40"
          @click="confirmAssignment"
        >
          Confirm Assignment
        </button>
      </div>
    </div>

    <!-- ROOM MAP MODAL -->
    <RoomMapModal
      :show="showRoomMap"
      :rooms="rooms"
      :selected-room-id="selectedRoomId"
      :unavailable-room-ids="occupiedRoomIds"
      @close="showRoomMap = false"
      @select-room="handleMapRoomSelection"
    />
  </div>
</template>

<script>
import { useFetchDataStore } from "@/store/fetch-data-store";
import RoomMapModal from "../modals/room-map-modal_iads.vue";

const DEFAULT_DAYS = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];

export default {
  name: "AssignUnscheduledModal",

  components: {
    RoomMapModal,
  },

  props: {
    show: {
      type: Boolean,
      default: false,
    },
    meeting: {
      type: Object,
      default: null,
    },
    candidates: {
      type: Array,
      default: () => [],
    },
    sectionName: {
      type: String,
      default: "",
    },
  },

  emits: ["close", "select", "select-room", "confirm"],

  data() {
    return {
      store: useFetchDataStore(),

      loadingData: false,

      selectedFaculty: null,
      selectedRoomId: "",

      searchFaculty: "",
      searchRoom: "",

      showRoomOptions: false,
      showRoomMap: false,

      validationError: "",

      days: DEFAULT_DAYS,

      form: {
        day: "",
        week_number: 1,
        meeting_index: 1,
        meetings_total: 1,
        start_hour: 8,
        duration: 9,
        counted_hours: 8,
        course_total_hours: 0,
        schedule_type: "face to face",
      },
    };
  },

  computed: {
    rooms() {
      return (this.store.rooms || [])
        .filter((room) => room.is_active === true || room.is_active === 1)
        .map((room) => {
          const roomId = room.room_id ?? room.id ?? room.roomId ?? room.roomID;

          return {
            ...room,
            room_id: roomId,
          };
        })
        .filter((room) => room.room_id != null);
    },
    finalSpecialSchedules() {
      return this.store.final_special_schedules || [];
    },

    faculties() {
      // Prefer candidates prepared by the parent. If none were supplied,
      // fall back to every available Faculty account from Pinia.
      const source = this.candidates.length
        ? this.candidates.map((candidate) =>
            candidate?.user ? { ...candidate.user, ...candidate } : candidate,
          )
        : this.store.rawusers || [];

      return source
        .filter((user) => {
          const role = String(user?.role || "")
            .trim()
            .toLowerCase();
          const active = user?.is_active;

          return (
            role === "faculty" &&
            active !== false &&
            active !== 0 &&
            active !== "0" &&
            String(active).toLowerCase() !== "false"
          );
        })
        .map((user) => {
          const id =
            user.id ??
            user.user_id ??
            user.faculty_id ??
            user.faculty?.faculty_id ??
            null;

          const fullName =
            user.full_name ||
            user.fullName ||
            [
              user.first_name || user.firstname,
              user.middle_name || user.middlename,
              user.last_name || user.lastname,
              user.suffix,
            ]
              .filter(Boolean)
              .join(" ")
              .replace(/\s+/g, " ")
              .trim();

          return {
            ...user,
            id,
            full_name: fullName || "Unnamed Faculty",
          };
        })
        .filter((user) => user.id != null);
    },

    filteredFaculties() {
      const search = this.searchFaculty.trim().toLowerCase();

      if (!search) return this.faculties;

      return this.faculties.filter((faculty) =>
        faculty.full_name.toLowerCase().includes(search),
      );
    },

    filteredRooms() {
      const search = this.searchRoom.trim().toLowerCase();

      if (!search) return this.rooms;

      return this.rooms.filter((room) =>
        String(room.room_name || "")
          .toLowerCase()
          .includes(search),
      );
    },

    occupiedRoomIds() {
      const current = this.meeting || {};

      const day = String(this.form.day || current.day || "").toLowerCase();

      const week = Number(this.form.week_number);
      const start = Number(this.form.start_hour);
      const duration = Number(this.form.duration);
      const end = start + duration;

      if (
        !day ||
        !Number.isFinite(week) ||
        week <= 0 ||
        !Number.isFinite(start) ||
        !Number.isFinite(duration) ||
        duration <= 0
      ) {
        return [];
      }

      const sameValue = (a, b) =>
        String(a ?? "")
          .trim()
          .toLowerCase() ===
        String(b ?? "")
          .trim()
          .toLowerCase();

      const ids = new Set();

      this.finalSpecialSchedules.forEach((schedule) => {
        if (!schedule || !schedule.room_id) return;

        // Same school year and semester
        if (!sameValue(schedule.school_year, current.school_year)) return;
        if (!sameValue(schedule.semester, current.semester)) return;

        // Same day and week
        if (!sameValue(schedule.day, day)) return;
        if (Number(schedule.week_number) !== week) return;

        const existingStart = Number(schedule.start_hour);
        const existingDuration = Number(schedule.duration);

        if (
          !Number.isFinite(existingStart) ||
          !Number.isFinite(existingDuration) ||
          existingDuration <= 0
        ) {
          return;
        }

        const existingEnd = existingStart + existingDuration;

        const overlaps = start < existingEnd && existingStart < end;

        if (overlaps) {
          ids.add(String(schedule.room_id));
        }
      });

      return Array.from(ids);
    },

    selectedRoom() {
      if (
        this.selectedRoomId === null ||
        this.selectedRoomId === undefined ||
        this.selectedRoomId === ""
      ) {
        return null;
      }

      const room = this.rooms.find(
        (item) => String(item.room_id) === String(this.selectedRoomId),
      );

      return room && !this.isRoomOccupied(room.room_id) ? room : null;
    },
    generatedTimeSlot() {
      const start = Number(this.form.start_hour);
      const duration = Number(this.form.duration);

      if (
        !Number.isFinite(start) ||
        !Number.isFinite(duration) ||
        duration <= 0 ||
        start < 0 ||
        start >= 24 ||
        start + duration > 24
      ) {
        return "";
      }

      return `${this.formatHour(start)} - ${this.formatHour(start + duration)}`;
    },

    canConfirm() {
      return Boolean(
        this.meeting &&
          this.selectedFaculty &&
          this.getFacultyId(this.selectedFaculty) != null &&
          this.selectedRoom &&
          this.selectedRoom.room_id != null &&
          this.form.day &&
          Number(this.form.week_number) > 0 &&
          Number(this.form.meeting_index) > 0 &&
          Number(this.form.meetings_total) > 0 &&
          Number(this.form.start_hour) >= 0 &&
          Number(this.form.duration) > 0 &&
          this.generatedTimeSlot,
      );
    },
  },

  watch: {
    show: {
      immediate: true,

      async handler(value) {
        if (value) {
          this.resetSelection();
          this.initializeForm();
          await this.loadData();
        } else {
          this.showRoomMap = false;
          this.showRoomOptions = false;
        }
      },
    },

    meeting: {
      deep: true,

      handler() {
        if (this.show) {
          this.initializeForm();
        }
      },
    },
  },

  methods: {
    // =========================================
    // LOAD DATA
    // =========================================

    async loadData() {
      this.loadingData = true;

      try {
        await Promise.all([
          this.store.fetchRooms(),
          this.store.fetchRawUsers(),
          this.store.fetchFinalSpecialSchedules(),
        ]);
      } catch (error) {
        console.error("Failed to fetch assignment data:", error);

        this.validationError =
          "Failed to load rooms or faculty. Please try again.";
      } finally {
        this.loadingData = false;
      }
    },

    // =========================================
    // RESET AND INITIALIZE
    // =========================================

    resetSelection() {
      this.selectedFaculty = null;
      this.selectedRoomId = "";

      this.searchFaculty = "";
      this.searchRoom = "";

      this.showRoomOptions = false;
      this.showRoomMap = false;

      this.validationError = "";
    },

    initializeForm() {
      const item = this.meeting || {};

      this.form = {
        day: item.day || "Saturday",

        week_number: Number(item.week_number ?? 1),

        meeting_index: Number(item.meeting_index ?? 1),

        meetings_total: Number(item.meetings_total ?? 1),

        start_hour: Number(item.start_hour ?? 8),

        duration: Number(item.duration ?? 9),

        counted_hours: Number(item.counted_hours ?? item.hours ?? 8),

        course_total_hours: Number(
          item.course_total_hours ?? item.total_hours ?? 0,
        ),

        schedule_type: item.schedule_type || "face to face",
      };

      this.selectedRoomId = item.room_id ? String(item.room_id) : "";
    },

    // =========================================
    // FACULTY
    // =========================================

    selectFaculty(faculty) {
      this.selectedFaculty = faculty;
      this.validationError = "";
    },

    isSelectedFaculty(faculty) {
      return String(this.selectedFaculty?.id) === String(faculty.id);
    },

    getFacultyId(faculty) {
      return faculty?.id ?? faculty?.user_id ?? faculty?.faculty_id ?? null;
    },

    // =========================================
    // ROOM
    // =========================================

    isRoomOccupied(roomId) {
      return this.occupiedRoomIds.includes(String(roomId));
    },

    selectRoom(room) {
      if (!room) return;

      const roomId = room.room_id ?? room.id ?? room.roomId ?? room.roomID;

      if (roomId == null || roomId === "") {
        console.error("Invalid room object:", room);

        this.validationError = "Selected room has no valid room ID.";
        return;
      }

      const normalizedRoom = {
        ...room,
        room_id: roomId,
      };

      if (this.isRoomOccupied(roomId)) {
        this.validationError =
          "This room is already assigned to another meeting during the selected time.";
        return;
      }

      this.selectedRoomId = String(roomId);
      this.searchRoom = normalizedRoom.room_name || "";

      this.showRoomOptions = false;
      this.validationError = "";

      console.log("ROOM SELECTED:", normalizedRoom);
      console.log("SELECTED ROOM ID:", this.selectedRoomId);
    },

    clearRoom() {
      this.selectedRoomId = "";
      this.searchRoom = "";
      this.validationError = "";
    },

    openRoomMap() {
      if (!this.rooms.length) {
        this.validationError = "No active rooms are available.";
        return;
      }

      this.showRoomOptions = false;
      this.showRoomMap = true;
    },

    handleMapRoomSelection(room) {
      console.log("RECEIVED ROOM FROM MAP:", room);

      const roomId = room?.room_id ?? room?.id ?? room?.roomId ?? room?.roomID;

      if (roomId == null) {
        console.error("Room ID is missing:", room);
        return;
      }

      this.selectedRoomId = roomId;

      console.log("SELECTED ROOM ID:", this.selectedRoomId);
      console.log("COMPUTED SELECTED ROOM:", this.selectedRoom);
    },
    getRoomBranchId(room) {
      return (
        room?.building?.buildingArea?.collegeBranch?.college_branch_id ??
        room?.college_branch_id ??
        null
      );
    },

    // =========================================
    // TIME
    // =========================================

    formatHour(value) {
      const totalMinutes = Math.round(Number(value) * 60);

      const hours = Math.floor(totalMinutes / 60);
      const minutes = totalMinutes % 60;

      const period = hours >= 12 ? "PM" : "AM";

      const displayHour = hours % 12 || 12;

      return `${displayHour}:${String(minutes).padStart(2, "0")} ${period}`;
    },

    semesterLabel(value) {
      const semester = String(value ?? "");

      if (semester === "1") return "1st Semester";
      if (semester === "2") return "2nd Semester";
      if (semester === "3") return "Summer";

      return semester || "-";
    },

    // =========================================
    // BUILD PAYLOAD
    // =========================================

    buildPayload() {
      const meeting = this.meeting || {};
      const faculty = this.selectedFaculty;
      const room = this.selectedRoom;

      if (!faculty || !room) {
        console.error("Missing faculty or selected room:", {
          faculty,
          room,
        });
        return null;
      }

      const facultyId = this.getFacultyId(faculty);

      // Normalize room ID
      const roomId =
        room.room_id ?? room.id ?? room.roomId ?? room.roomID ?? null;

      if (roomId == null) {
        console.error("Selected room has no valid room ID:", room);
        return null;
      }

      // Normalize room details

      const payload = {
        // CLASS DETAILS
        class_id: meeting.class_id,
        set_name: meeting.set_name,

        course_level: meeting.course_level,
        course_code: meeting.course_code,
        course_id: meeting.course_id,

        program_id: meeting.program_id,
        program_code: meeting.program_code,
        program_name: meeting.program_name,
        program_category: meeting.program_category,

        institute_id: meeting.institute_id,
        type: meeting.type,

        // SCHOOL YEAR
        school_year: meeting.school_year,
        semester: meeting.semester,

        // MEETING DETAILS
        day: this.form.day,
        week_number: Number(this.form.week_number),
        meeting_index: Number(this.form.meeting_index),
        meetings_total: Number(this.form.meetings_total),

        start_hour: Number(this.form.start_hour),
        duration: Number(this.form.duration),

        time_slot: this.generatedTimeSlot,

        counted_hours: Number(this.form.counted_hours),
        course_total_hours: Number(this.form.course_total_hours),

        schedule_type: this.form.schedule_type,

        // ROOM DETAILS
        room_id: room?.room_id ?? null,
        room_name: room?.room_name ?? null,
        room_type: room?.room_type ?? null,
        room_capacity: room?.room_capacity ?? null,

        college_branch_id:
          room?.building?.buildingArea?.collegeBranch?.college_branch_id ??
          room?.college_branch_id ??
          null,

        // CLASS SIZE
        class_size: meeting.class_size ?? 24,

        // FACULTY DETAILS
        faculty_id: facultyId,
        faculty_name: faculty.full_name,
        employment_type: faculty.employment_type,
      };

      console.log("FINAL ASSIGNMENT PAYLOAD:", payload);

      return payload;
    },

    // =========================================
    // CONFIRM ASSIGNMENT
    // =========================================

    confirmAssignment() {
      this.validationError = "";

      // Validate meeting
      if (!this.meeting) {
        this.validationError = "No meeting selected.";
        return;
      }

      // Validate faculty
      if (!this.selectedFaculty) {
        this.validationError = "Please select a faculty member.";
        return;
      }

      const facultyId = this.getFacultyId(this.selectedFaculty);

      if (facultyId == null || facultyId === "") {
        this.validationError = "The selected faculty has no valid ID.";
        return;
      }

      // Validate room
      if (!this.selectedRoom) {
        this.validationError = "Please select a valid and available room.";
        return;
      }

      // Validate day
      if (!this.form.day) {
        this.validationError = "Please select a meeting day.";
        return;
      }

      // Validate meeting time
      if (!this.generatedTimeSlot) {
        this.validationError = "Please enter a valid start hour and duration.";
        return;
      }

      // Validate meeting index
      if (Number(this.form.meeting_index) > Number(this.form.meetings_total)) {
        this.validationError =
          "Meeting index cannot be greater than total meetings.";
        return;
      }

      // Validate room availability again
      if (this.isRoomOccupied(this.selectedRoom.room_id)) {
        this.validationError = "The selected room is already occupied.";
        return;
      }

      // Build payload
      const payload = this.buildPayload();

      if (!payload) {
        this.validationError = "Unable to generate assignment payload.";
        return;
      }

      // Required fields
      const requiredFields = [
        "class_id",
        "course_id",
        "faculty_id",
        "room_id",
        "day",
        "week_number",
        "meeting_index",
        "meetings_total",
        "start_hour",
        "duration",
        "school_year",
        "semester",
      ];

      const missingFields = requiredFields.filter(
        (field) =>
          payload[field] === null ||
          payload[field] === undefined ||
          payload[field] === "",
      );

      if (missingFields.length) {
        this.validationError = `Missing required meeting data: ${missingFields.join(
          ", ",
        )}.`;

        console.error("Missing assignment fields:", missingFields);

        console.error("Incomplete assignment payload:", payload);

        return;
      }

      // DEBUG
      console.log(
        "FINAL ASSIGNMENT PAYLOAD:",
        JSON.stringify(payload, null, 2),
      );

      // SEND TO PARENT
      this.$emit("confirm", payload);

      // Retain previous integrations
      this.$emit("select", this.selectedFaculty);
      this.$emit("select-room", this.selectedRoom);
    },
  },
};
</script>

<style scoped>
.field-label {
  display: block;
  margin-bottom: 6px;
  font-size: 11px;
  font-weight: 600;
  color: #6b7280;
}

.field-value {
  margin-top: 4px;
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
}

.field-input {
  width: 100%;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: white;
  padding: 10px 12px;
  font-size: 13px;
  color: #374151;
  outline: none;
  transition: border-color 0.15s ease;
}

.field-input:focus {
  border-color: #059669;
  box-shadow: 0 0 0 2px rgb(16 185 129 / 10%);
}
</style>
