<template>
  <div class="flex flex-col h-[82vh]">
    <!-- TODO  Top Controls -->

    <FacultyTopControls
      v-model:searchQuery="searchQuery"
      v-model:isJoined="isJoined"
      :showFacultyTable="showFacultyTable"
      :showCompareSelection="showCompareSelection"
      v-model:compareInstructorA="compareInstructorA"
      v-model:compareInstructorB="compareInstructorB"
      :instructorList="Object.keys(groupedSchedule)"
      @toggleFacultyTable="showFacultyTable = !showFacultyTable"
      @toggleCompareSelection="toggleShowCompareSelection"
      @compare="showCompareFacultyCards"
      @backFromCompare="backFromCompare"
    />

    <!-- TODO  Scrollable Content -->
    <div class="flex-1 overflow-y-auto mt-2">
      <!-- LOADING STATE: outside the faculty-card v-for -->
      <div
        v-if="loading"
        class="flex min-h-[400px] w-full flex-col items-center justify-center rounded-xl border border-gray-200 bg-white"
      >
        <div
          class="h-12 w-12 animate-spin rounded-full border-4 border-gray-200 border-t-emerald-600"
          role="status"
          aria-label="Loading faculty schedules"
        ></div>
        <p class="mt-4 text-sm font-semibold text-gray-700">
          Fetching faculty schedules...
        </p>
        <p class="mt-1 text-xs text-gray-400">
          Please wait while the data is loading.
        </p>
      </div>

      <!-- FACULTY CARDS -->
      <div
        v-else-if="Object.keys(paginatedFacultyCards).length > 0"
        :class="[
          'gap-2 grid h-auto',
          showCompareView
            ? 'grid-cols-1 md:grid-cols-2 h-[87vh] overflow-y-auto'
            : Object.keys(filteredBySearch).length === 1
            ? 'grid-cols-1'
            : 'grid-cols-1 md:grid-cols-2 lg:grid-cols-2 overflow-y-auto',
        ]"
        class="overflow-y-auto scrollbar-hide"
      >
        <div
          v-for="(records, instructor) in paginatedFacultyCards"
          :key="instructor"
          class="bg-white rounded-xl border flex flex-col shadow-sm overflow-hidden"
        >
          <!-- Header -->
          <div
            class="flex justify-between items-center bg-defaultGreen text-white px-3 py-3 font-semibold text-sm rounded-t-xl"
          >
            <div class="flex flex-col">
              <div class="flex gap-2">
                <span class="text-md font-bold">{{ instructor }}</span>
                <!-- Status -->
                <!-- <span
                  v-if="
                    Number(facultyTotalUnits[instructor].totalUnits) >
                    Number(facultyTotalUnits[instructor].unitLoad)
                  "
                  class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs bg-white/90 text-red-700 border border-red-200"
                >
                  Overload
                </span> -->
              </div>
              <span class="text-sm text-green-100 mt-3">
                {{ records[0]?.faculty_program_code }}
              </span>
            </div>
            <div class="flex flex-col items-end">
              <div
                v-if="facultyTotalUnits[instructor]"
                class="flex items-center gap-2 mt-1"
              >
                <div
                  class="rounded-lg bg-white/10 px-4 py-1.5 backdrop-blur-sm flex items-center gap-2"
                >
                  <p class="text-[11px] uppercase tracking-wider text-white">
                    Hours per Week:
                  </p>

                  <p class="text-[11px] font-semibold">
                    {{ facultyTotalWorkHours[instructor] || 0 }}
                    <span>Hours</span>
                  </p>
                </div>
                <!-- Set Load -->
                <div
                  class="rounded-lg bg-white/10 px-4 py-1.5 backdrop-blur-sm flex items-center gap-2"
                >
                  <p class="text-[11px] uppercase tracking-wider text-white">
                    Set Load:
                  </p>
                  <p class="text-xs font-semibold">
                    {{ facultyTotalUnits[instructor].unitLoad }}
                    <span class="">Units</span>
                  </p>
                </div>

                <!-- Total Units -->
                <div
                  class="rounded-lg px-4 py-1.5 backdrop-blur-sm flex items-center gap-2"
                  :class="
                    Number(facultyTotalUnits[instructor].totalUnits) >
                    Number(facultyTotalUnits[instructor].unitLoad)
                      ? 'bg-red-600/70 text-red-100 border border-red-300'
                      : 'bg-white/10 text-white'
                  "
                >
                  <p class="text-[10px] uppercase tracking-wider">
                    Total Units
                  </p>
                  <p class="text-xs font-semibold">
                    {{ facultyTotalUnits[instructor].totalUnits }}
                    <span class="">Units</span>
                  </p>
                </div>
              </div>
              <button
                @click="openEditInstructorModal(instructor)"
                class="border border-white hover:bg-white hover:text-defaultGreen text-white px-3 py-1 mt-2 rounded-lg text-xs transition"
              >
                Edit
              </button>
            </div>
          </div>

          <!-- Table wrapper -->
          <!-- Table wrapper -->
          <div
            class="relative overflow-x-auto overflow-y-auto flex-1 min-h-[300px]"
          >
            <table class="w-full text-left border-collapse">
              <thead class="bg-gray-200 sticky top-0 z-0">
                <tr class="text-gray-700 bg-gray-200 border">
                  <th class="py-3 w-2 text-center text-gray-700 bg-gray-50">
                    Time
                  </th>
                  <th
                    v-for="day in days"
                    :key="day"
                    class="px-4 py-2 text-center w-2 text-gray-700 bg-gray-50"
                  >
                    {{ day }}
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="slot in timeSlots"
                  :key="slot.start + slot.end"
                  class="odd:bg-white even:bg-gray-50"
                  :style="{ height: timeSlotHeight + 'px' }"
                >
                  <!-- Time Column -->
                  <td
                    class="border text-center whitespace-nowrap text-gray-700 p-0 text-[11px] leading-none"
                    :style="{
                      height: timeSlotHeight + 'px',
                      boxSizing: 'border-box',
                    }"
                  >
                    {{ formatTime(slot.start) }} - {{ formatTime(slot.end) }}
                  </td>

                  <!-- Schedule Cells -->
                  <td
                    v-for="day in days"
                    :key="day"
                    class="relative border p-0 overflow-visible transition-colors"
                    @click.self="clearScheduleSelection"
                    :class="{
                      // Red cells show destinations that would create a conflict.
                      // The live preview takes priority over the precomputed map.
                      'bg-red-100 border-red-400':
                        draggedRecord &&
                        ((dragConflictMap[
                          `${instructor}-${day}-${slot.start}`
                        ] &&
                          !isDragPreviewCell(instructor, day, slot.start)) ||
                          isDragPreviewConflictCell(
                            instructor,
                            day,
                            slot.start,
                          )),

                      // Green cells show the full duration at the current valid drop position.
                      'bg-emerald-100 border-emerald-400':
                        draggedRecord &&
                        isDragPreviewCell(instructor, day, slot.start) &&
                        !isDragPreviewConflict(),
                    }"
                    @dragover.prevent="
                      onDragOver($event, instructor, day, slot.start)
                    "
                    @drop="
                      showCompareView &&
                        onDrop($event, instructor, day, slot.start)
                    "
                  >
                    <template
                      v-for="item in getScheduleForCell(slot, day, instructor)"
                      :key="item.id"
                    >
                      <div
                        v-if="isStartingSlot(item, slot)"
                        :draggable="
                          showCompareView &&
                          canEditSchedule(item) &&
                          !(isJoined && Number(item.class_size) >= 30)
                        "
                        @click.stop="handleScheduleClick(item)"
                        @dblclick.stop="handleDoubleClick(item)"
                        @dragstart="onDragStart($event, item)"
                        @mouseenter="
                          !isDragging && scheduleHoverStart($event, item)
                        "
                        @dragend="clearDragState"
                        @mouseleave="scheduleHoverEnd"
                        :class="[
                          'absolute inset-x-1 border rounded-md text-[11px] p-1 shadow-sm overflow-hidden transition-all duration-200 whitespace-nowrap',
                          isGroupSelected(item)
                            ? 'border-indigo-600 bg-indigo-100 ring-2 ring-indigo-400'
                            : '',
                          // temp schedule
                          item.id?.toString().startsWith('temp-')
                            ? 'bg-purple-200 border-purple-400 text-purple-900'
                            : // cannot edit schedule → gray style
                            !canEditSchedule(item)
                            ? 'bg-gray-200 border-gray-300 text-gray-500 opacity-80 cursor-not-allowed'
                            : // normal type color
                              getTypeColor(item.type),

                          // room conflict
                          hasRoomConflict(item) && !isJoined
                            ? 'bg-red-300 border-red-500 text-red-900'
                            : '',

                          // swap selected
                          swapSelection.includes(item)
                            ? 'border-yellow-500 bg-yellow-100'
                            : '',

                          // joined schedule
                          item.is_joined ? 'bg-blue-100 border-blue-400' : '',

                          // joined disabled
                          isJoined && Number(item.class_size) >= 30
                            ? 'opacity-50 pointer-events-none cursor-not-allowed'
                            : '',

                          // hover only if editable
                          canEditSchedule(item)
                            ? 'cursor-pointer hover:bg-yellow-100'
                            : '',
                          draggedRecord?.id === item.id
                            ? 'schedule-dragging'
                            : '',
                        ]"
                        :style="{
                          position: 'absolute',
                          top: getBlockTop(item, slot.start) + 'px',
                          height: getBlockHeight(item) + 'px',
                          width: 'calc(100% - 0.5rem)',
                          boxSizing: 'border-box',
                          zIndex: 10,
                        }"
                      >
                        <!-- Mode Badge -->
                        <span
                          v-if="item.mode"
                          :class="[
                            'absolute top-1 right-1 w-auto h-4 px-1 rounded-full text-[10px] font-bold flex items-center justify-center text-white',
                            item.mode === 'face to face' ? 'bg-orange-500' : '',
                            item.mode === 'online' ? 'bg-purple-500' : '',
                          ]"
                        >
                          {{ item.mode === "face to face" ? "F2F" : "OL" }}
                        </span>

                        <!-- Join Badge -->
                        <span
                          v-if="item.is_joined"
                          class="absolute bottom-2 right-2 px-2 h-5 flex items-center justify-center bg-blue-600 text-white text-[10px] font-bold rounded-full shadow"
                        >
                          J
                        </span>

                        <!-- ===========================
     Temporary Group Card
=========================== -->
                        <template v-if="isTemporaryGrouped(item)">
                          <div
                            :class="[
                              'relative h-full rounded-lg border-2 shadow-md overflow-hidden transition-all duration-200 hover:shadow-xl hover:-translate-y-0.5',

                              item.id?.toString().startsWith('temp-')
                                ? 'bg-purple-50 border-purple-400'
                                : !canEditSchedule(item)
                                ? 'bg-gray-100 border-gray-300'
                                : getTypeColor(item.type),

                              hasRoomConflict(item) && !isJoined
                                ? 'border-red-500 bg-red-100'
                                : '',

                              item.is_joined
                                ? 'border-blue-400 bg-blue-50'
                                : '',
                            ]"
                          >
                            <!-- Group Badge -->
                            <div
                              class="absolute top-1 right-1 flex items-center gap-1 rounded-full bg-indigo-600 px-2 py-0.5 text-[9px] font-bold text-white"
                            >
                              {{ getTemporaryGroupCount(item) }}
                            </div>

                            <!-- Mode -->
                            <span
                              v-if="item.mode"
                              :class="[
                                'absolute bottom-1 right-1 px-1 h-4 rounded-full text-[9px] text-white font-bold',

                                item.mode === 'face to face'
                                  ? 'bg-orange-500'
                                  : 'bg-purple-500',
                              ]"
                            >
                              {{ item.mode === "face to face" ? "F2F" : "OL" }}
                            </span>

                            <!-- Join -->
                            <span
                              v-if="item.is_joined"
                              class="absolute top-1 left-1 w-5 h-5 rounded-full bg-blue-600 text-white text-[9px] flex items-center justify-center"
                            >
                              J
                            </span>

                            <!-- Content -->
                            <div
                              class="h-full flex flex-col justify-center px-2"
                            >
                              <div class="font-bold truncate">
                                {{ item.course_code }}
                              </div>

                              <div class="truncate text-[10px] text-gray-600">
                                {{ item.display_program_code }}-{{
                                  item.set_name
                                }}
                              </div>

                              <div class="truncate text-[10px] text-gray-500">
                                {{ item.room_name }}
                              </div>
                            </div>
                          </div>
                        </template>

                        <!-- ===========================
     Normal Schedule
=========================== -->
                        <template v-else>
                          <!-- Temporary Group Badge -->
                          <span
                            v-if="isTemporaryGrouped(item)"
                            class="absolute top-1 left-1 flex items-center gap-1 px-2 py-0.5 rounded-full bg-indigo-600 text-white text-[9px] font-bold shadow"
                          >
                            🗂 {{ getTemporaryGroupCount(item) }}
                          </span>
                          <div class="truncate font-semibold">
                            {{ item.course_code }}
                          </div>

                          <div class="truncate">
                            {{ item.room_name }}
                          </div>

                          <div class="truncate">
                            <template
                              v-if="item.is_joined && item.join_group_id"
                            >
                              {{
                                finalSchedules
                                  .filter(
                                    (s) =>
                                      s.join_group_id === item.join_group_id,
                                  )
                                  .map(
                                    (s) =>
                                      `${s.display_program_code}-${s.set_name}`,
                                  )
                                  .join(" + ")
                              }}
                            </template>

                            <template v-else>
                              {{ item.display_program_code }}-{{
                                item.set_name
                              }}
                            </template>
                          </div>
                        </template>
                        <!-- Conflict Button -->
                        <!-- Conflict Icon -->
                        <button
                          v-if="hasRoomConflict(item) && !isJoined"
                          @click.stop="openConflictModal(item)"
                          class="absolute bottom-1 right-1 flex items-center justify-center w-4 h-4 rounded-md bg-red-600 text-white text-[9px] font-bold shadow hover:bg-red-700"
                          title="View conflict"
                        >
                          !
                        </button>
                        <!-- <div class="w-full flex justify-center mt-1">
                          <button
                            v-if="hasRoomConflict(item) && !isJoined"
                            @click.stop="openConflictModal(item)"
                            class="px-2 h-5 text-[10px] bg-red-100 text-red-600 rounded"
                          >
                            ⚠ View
                          </button>
                        </div> -->
                      </div>
                    </template>
                  </td>
                </tr>
              </tbody>
            </table>
            <!-- 🔍 Schedule Tooltip -->
            <div
              v-if="scheduleTooltipVisible && tooltipItem"
              ref="scheduleTooltip"
              class="fixed z-[9999] pointer-events-none"
              :style="{
                top: tooltipY + 'px',
                left: tooltipX + 'px',
                visibility: tooltipPositionReady ? 'visible' : 'hidden',
              }"
            >
              <div
                class="w-[280px] overflow-hidden rounded-xl border border-gray-200 bg-white"
              >
                <!-- Header -->
                <div
                  class="border-b border-gray-100 bg-gradient-to-r from-emerald-50 to-white px-4 py-3"
                >
                  <div class="flex items-start justify-between gap-3">
                    <div>
                      <p
                        class="text-[10px] font-semibold uppercase tracking-wide text-gray-400"
                      >
                        Schedule Details
                      </p>

                      <h3
                        class="mt-0.5 text-sm font-bold text-defaultGreen leading-tight"
                      >
                        {{ tooltipItem.course_code }}
                      </h3>
                    </div>

                    <span
                      v-if="tooltipItem.mode"
                      class="shrink-0 inline-flex items-center rounded-full px-2.5 py-1 text-[9px] font-semibold text-white shadow-sm"
                      :class="
                        tooltipItem.mode === 'face to face'
                          ? 'bg-orange-500'
                          : 'bg-purple-500'
                      "
                    >
                      {{
                        tooltipItem.mode === "face to face"
                          ? "Face to Face"
                          : "Online"
                      }}
                    </span>
                  </div>
                </div>

                <!-- Body -->
                <div class="px-4 py-3">
                  <div class="space-y-3 text-[11px] text-gray-700">
                    <!-- Faculty -->
                    <!-- <div>
                      <p
                        class="text-[9px] font-semibold uppercase tracking-wide text-gray-400"
                      >
                        Faculty
                      </p>
                      <p class="mt-0.5 font-semibold text-gray-800">
                        {{ tooltipItem.faculty_name || "Not assigned" }}
                      </p>
                    </div> -->

                    <!-- Year and Section -->
                    <div>
                      <p
                        class="text-[9px] font-semibold uppercase tracking-wide text-gray-400"
                      >
                        Year & Section
                      </p>

                      <div class="mt-1 space-y-1">
                        <template
                          v-if="
                            tooltipItem.is_joined && tooltipItem.join_group_id
                          "
                        >
                          <div
                            v-for="s in finalSchedules.filter(
                              (s) =>
                                s.join_group_id === tooltipItem.join_group_id,
                            )"
                            :key="s.class_id"
                            class="rounded-lg border border-gray-100 bg-gray-50 px-2.5 py-1.5"
                          >
                            <p class="font-semibold text-gray-800">
                              {{ s.display_program_code }} -
                              {{ s.set_name }}
                            </p>
                            <p class="text-[10px] text-gray-500">
                              Class Size: {{ s.class_size }}
                            </p>
                          </div>
                        </template>

                        <template v-else>
                          <div
                            class="rounded-lg border border-gray-100 bg-gray-50 px-2.5 py-1.5"
                          >
                            <!-- <p class="font-semibold text-gray-800">
                              {{ tooltipItem.display_institute_name }}
                            </p>

                            <p class="text-[10px] text-gray-600">
                              {{ tooltipItem.display_program_name }}
                              ({{ tooltipItem.display_program_code }})
                            </p> -->

                            <p class="font-semibold text-gray-800">
                              {{ tooltipItem.display_program_code }}-{{
                                tooltipItem.set_name
                              }}
                            </p>
                            <p class="text-[10px] text-gray-500">
                              Class Size: {{ tooltipItem.class_size }}
                            </p>
                          </div>
                        </template>
                      </div>
                    </div>

                    <!-- Details Grid -->
                    <div class="grid grid-cols-2 gap-2">
                      <div class="rounded-lg bg-gray-50 px-2.5 py-2">
                        <p
                          class="text-[9px] font-semibold uppercase text-gray-400"
                        >
                          Room
                        </p>
                        <p class="mt-0.5 font-semibold text-gray-800">
                          {{ tooltipItem.room_name || "TBA" }}
                        </p>
                      </div>

                      <div class="rounded-lg bg-gray-50 px-2.5 py-2">
                        <p
                          class="text-[9px] font-semibold uppercase text-gray-400"
                        >
                          Day
                        </p>
                        <p class="mt-0.5 font-semibold text-gray-800">
                          {{ tooltipItem.day || "-" }}
                        </p>
                      </div>

                      <div class="rounded-lg bg-gray-50 px-2.5 py-2 col-span-2">
                        <p
                          class="text-[9px] font-semibold uppercase text-gray-400"
                        >
                          Time
                        </p>
                        <p class="mt-0.5 font-semibold text-gray-800">
                          {{ formatTime(tooltipItem.start_hour) }} –
                          {{
                            formatTime(
                              tooltipItem.start_hour +
                                Number(tooltipItem.duration),
                            )
                          }}
                        </p>
                      </div>

                      <div class="rounded-lg bg-gray-50 px-2.5 py-2">
                        <p
                          class="text-[9px] font-semibold uppercase text-gray-400"
                        >
                          Type
                        </p>
                        <p class="mt-0.5 font-semibold text-gray-800">
                          {{ tooltipItem.type || "-" }}
                        </p>
                      </div>

                      <div class="rounded-lg bg-gray-50 px-2.5 py-2">
                        <p
                          class="text-[9px] font-semibold uppercase text-gray-400"
                        >
                          Campus
                        </p>
                        <p class="mt-0.5 font-semibold text-gray-800 truncate">
                          {{
                            getCollegeBranchName(tooltipItem.college_branch_id)
                          }}
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- EMPTY STATE: loading has finished but there are no matching cards -->
      <div
        v-else
        class="flex min-h-[300px] w-full flex-col items-center justify-center rounded-xl border border-gray-200 bg-white"
      >
        <div
          class="flex h-14 w-14 items-center justify-center rounded-full bg-gray-100"
        >
          <span class="text-2xl" aria-hidden="true">📅</span>
        </div>
        <p class="mt-3 text-sm font-semibold text-gray-700">
          No Faculty Schedules Found
        </p>
        <p class="mt-1 text-xs text-gray-400">
          There are currently no schedules available.
        </p>
      </div>

      <div
        v-if="!loading && !showFacultyTable && totalCardPages > 1"
        class="flex justify-center items-center gap-2 mt-4 w-full"
      >
        <button
          @click="currentCardPage--"
          :disabled="currentCardPage === 1"
          class="px-3 py-1 rounded-lg bg-gray-200 disabled:opacity-50"
        >
          &lt;
        </button>

        <span class="text-sm font-medium text-gray-600">
          Page {{ currentCardPage }} of {{ totalCardPages }}
        </span>

        <button
          @click="currentCardPage++"
          :disabled="currentCardPage === totalCardPages"
          class="px-3 py-1 rounded-lg bg-gray-200 disabled:opacity-50"
        >
          &gt;
        </button>
      </div>
    </div>
  </div>
  <!-- Conflict Modal -->
  <ConflictModal
    :visible="conflictModalVisible"
    :schedule="selectedSchedule"
    :conflicts="conflictRecords"
    @close="conflictModalVisible = false"
  />

  <!-- JOIN VALIDATION MODAL -->
  <JoinValidationModal
    :visible="joinValidationModalVisible"
    :pendingJoinRecord="pendingJoinRecord"
    :pendingJoinTargets="pendingJoinTargets"
    @cancel="cancelJoin"
    @confirm="confirmJoin"
  />

  <!-- Unjoin Confirmation Modal -->
  <UnjoinModal
    :visible="unjoinModalVisible"
    @close="cancelUnjoin"
    @confirm="confirmUnjoin"
  />

  <!-- TODO  Edit Instructor Modal -->
  <editSchedule
    :show="showEditModal"
    :instructorData="editInstructorData"
    :activeSchoolYear="activeSchoolYear"
    @close="showEditModal = false"
    @saved="handleModalSaved"
    @refresh="fetchFinalSchedules"
  />
</template>

<script>
import axios from "axios";
// import icon from "@/assets/icon.vue";
import { useFetchDataStore } from "@/store/fetch-data-store";
import editSchedule from "../modals/edit-schedule.vue";
import { toast } from "vue3-toastify";
import FacultyTopControls from "../faculty-components/faculty-top-controls.vue";
import ConflictModal from "../faculty-components/conflict-modal.vue";
import UnjoinModal from "../faculty-components/unjoin-validation-modal.vue";
import JoinValidationModal from "../faculty-components/join-validation-modal.vue";
import { eventBus } from "@/bus/event-bus";
export default {
  name: "FacultySchedule",
  components: {
    // icon,
    editSchedule,
    FacultyTopControls,
    ConflictModal,
    UnjoinModal,
    JoinValidationModal,
  },
  data() {
    return {
      tooltipPositionReady: false,
      joinGroupCounter: 1,
      user: {},
      isJoined: false,
      groupedSchedule: {},
      filteredGroupedSchedule: {},
      finalSchedules: [],
      loading: true,
      error: null,
      showFacultyTable: false,
      selectedInstructor: null,
      selectedInstituteId: "",
      selectedProgramId: "",
      confirmSaveModal: false,
      days: [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
      ],

      // this is one hour slot, so we can generate 14 slots from 7am to 9pm
      // timeSlots: Array.from({ length: 14 }, (_, i) => ({
      //   start: 7 + i, // 7, 8, 9 ... 20
      //   end: 8 + i, // 8, 9, 10 ... 21
      // })),

      timeSlots: Array.from({ length: 28 }, (_, i) => ({
        start: 7 + i * 0.5,
        end: 7 + (i + 1) * 0.5,
      })),

      progress: 0,
      progressInterval: null,

      currentPage: 1,
      itemsPerPage: 10,
      timeSlotHeight: 30,
      pageWindow: 3,
      schoolYears: [],
      swapSelection: [],
      showEditModal: false,
      editInstructorData: [],
      compareInstructorA: "",
      compareInstructorB: "",

      showCompareSelection: false,
      conflictModalVisible: false,
      scheduleTooltipVisible: false,
      tooltipItem: null,
      tooltipX: 0,
      tooltipY: 0,
      draggedRecord: null,
      allSchedulesForConflict: [],
      conflictStatusById: {},
      lastDragCellKey: null,
      dragFramePending: false,
      pendingDragTarget: null,
      dragPreview: {
        instructor: null,
        day: null,
        start: null,
      },
      dragConflictMap: {},
      conflictPreview: [],
      selectedSchedule: null,
      conflictRecords: [],
      visibleCardCount: 6,
      currentCardPage: 1,
      cardsPerPage: 6,
      joinValidationModalVisible: false,
      joinTargetRecord: null,
      joinEligibleRecords: [],
      pendingJoinRecord: null,
      pendingJoinTargets: [],
      isDragging: false,
      unjoinModalVisible: false,
      unjoinTargetRecord: null,
      scheduleIndex: {
        byDay: {},
        byFaculty: {},
        byRoom: {},
        byClass: {},
      },
      joinIndex: {},
      searchQuery: "",
      activeSchoolYear: null,
      showCompareView: false,
      hoverTimer: null,
      selectedDragGroup: [],
      dragGroupMode: false,

      dragRecords: [],
      temporaryGroups: {},
      currentConflictIndex: 0,
      clickCount: 0,
      clickTimer: null,
    };
  },

  computed: {
    facultyTotalWorkHours() {
      const result = {};

      Object.entries(this.filteredGroupedSchedule).forEach(
        ([faculty, schedules]) => {
          const totalHours = schedules.reduce((total, sched) => {
            return total + Number(sched.duration || 0);
          }, 0);

          result[faculty] = Number(totalHours.toFixed(2));
        },
      );

      return result;
    },
    currentConflict() {
      return this.conflicts[this.currentConflictIndex] || {};
    },
    filteredBySearch() {
      if (!this.searchQuery) return this.filteredGroupedSchedule;

      const q = this.searchQuery.toLowerCase();

      return Object.fromEntries(
        Object.entries(this.filteredGroupedSchedule).filter(
          ([name, schedules]) =>
            name.toLowerCase().includes(q) ||
            schedules.some((s) =>
              [s.course_code, s.room_name, s.set_name, s.day]
                .join(" ")
                .toLowerCase()
                .includes(q),
            ),
        ),
      );
    },

    collegeBranches() {
      const store = useFetchDataStore();
      return store.college_branch || [];
    },
    scheduleIndexByDay() {
      const map = {};
      this.finalSchedules.forEach((s) => {
        if (!map[s.day]) map[s.day] = [];
        map[s.day].push(s);
      });
      return map;
    },
    isDraggable(record) {
      // If Join is active and class size >= 30 → not draggable
      return !(this.isJoined && Number(record.class_size) >= 30);
    },
    paginatedFacultyCards() {
      const entries = Object.entries(this.filteredBySearch); // ✅ FIXED

      if (this.showCompareView) {
        return Object.fromEntries(entries);
      }

      const start = (this.currentCardPage - 1) * this.cardsPerPage;
      const end = start + this.cardsPerPage;

      return Object.fromEntries(entries.slice(start, end));
    },
    totalCardPages() {
      return Math.ceil(
        Object.keys(this.filteredBySearch).length / this.cardsPerPage,
      );
    },
    paginatedSource() {
      if (!this.searchQuery) return this.filteredGroupedSchedule;

      const q = this.searchQuery.toLowerCase();
      return Object.fromEntries(
        Object.entries(this.filteredGroupedSchedule).filter(([name]) =>
          name.toLowerCase().includes(q),
        ),
      );
    },
    visibleFacultyCards() {
      return Object.entries(this.filteredBySearch).slice(
        0,
        this.visibleCardCount,
      );
    },

    hasMoreCards() {
      return Object.keys(this.filteredBySearch).length > this.visibleCardCount;
    },

    rawusers() {
      const store = useFetchDataStore();
      return Array.isArray(store.rawusers) ? store.rawusers : [];
    },

    coursesList() {
      const store = useFetchDataStore();
      return Array.isArray(store.courses) ? store.courses : [];
    },
    // Total units per faculty
    facultyTotalUnits() {
      const result = {};

      Object.entries(this.filteredGroupedSchedule).forEach(
        ([faculty, schedules]) => {
          let totalUnits = 0;

          // prevent duplicate counting
          const counted = new Set();

          schedules.forEach((sched) => {
            const key = `${sched.set_name}-${sched.course_code}`;

            // skip if already counted
            if (counted.has(key)) return;

            counted.add(key);

            const course = this.coursesList.find(
              (c) => c.course_code === sched.course_code,
            );

            if (!course) return;

            const lec = Number(course.course_lec || 0);
            const lab = Number(course.course_lab || 0);
            let compute = 0;
            compute = lab * 2.25;
            totalUnits += lec + compute;
          });

          // Find faculty in raw users
          const user = this.rawusers.find(
            (u) =>
              `${u.first_name} ${u.last_name}`.trim().toLowerCase() ===
              faculty.trim().toLowerCase(),
          );

          result[faculty] = {
            totalUnits: Number(totalUnits.toFixed(2)),
            unitLoad: Number(user?.unit_load || 0),
          };
        },
      );

      return result;
    },

    uniqueInstitutes() {
      const store = useFetchDataStore();
      const institutes = store.institutes || [];
      return Array.from(
        new Set(this.finalSchedules.map((s) => s.institute_id)),
      ).map((id) => {
        const inst = institutes.find((i) => i.institute_id === id);
        return inst
          ? { id, name: inst.institute_name }
          : { id, name: `Institute ${id}` };
      });
    },
    // Map program IDs to their names (filtered by selectedInstituteId if any)
    filteredPrograms() {
      const store = useFetchDataStore();
      const programs = store.programs || [];

      const programIds = Array.from(
        new Set(
          this.finalSchedules
            .filter((s) =>
              this.selectedInstituteId
                ? String(s.institute_id) === String(this.selectedInstituteId)
                : true,
            )
            .map((s) => s.program_id),
        ),
      );

      return programIds.map((id) => {
        const prog = programs.find((p) => String(p.program_id) === String(id));
        return prog
          ? { id, name: prog.program_code }
          : { id, name: `Program ${id}` };
      });
    },
    // Compute latest active school year dynamically
    latestActiveSchoolYear() {
      if (!this.schoolYears.length) return null;
      const activeYears = this.schoolYears.filter((y) => y.is_active);
      if (!activeYears.length) return null;
      return activeYears.reduce((latest, current) =>
        new Date(current.updated_at) > new Date(latest.updated_at)
          ? current
          : latest,
      );
    },
    totalPages() {
      return Math.ceil(
        Object.keys(this.filteredBySearch).length / this.itemsPerPage,
      );
    },
    startIndex() {
      return (this.currentPage - 1) * this.itemsPerPage + 1;
    },
    endIndex() {
      return Math.min(
        this.currentPage * this.itemsPerPage,
        Object.keys(this.filteredGroupedSchedule).length,
      );
    },
    pageNumbers() {
      let pages = [];
      const halfWindow = Math.floor(this.pageWindow / 2);
      let start = Math.max(1, this.currentPage - halfWindow);
      let end = Math.min(this.totalPages, start + this.pageWindow - 1);

      // Adjust start if not enough pages at the end
      start = Math.max(1, end - this.pageWindow + 1);

      for (let i = start; i <= end; i++) {
        pages.push(i);
      }
      return pages;
    },

    paginatedFaculty() {
      const entries = Object.entries(this.filteredBySearch);

      const start = (this.currentPage - 1) * this.itemsPerPage;
      const end = start + this.itemsPerPage;

      return Object.fromEntries(entries.slice(start, end));
    },

    searchedFaculty() {
      if (!this.searchQuery) return this.filteredGroupedSchedule;
      const query = this.searchQuery.toLowerCase();
      return Object.fromEntries(
        Object.entries(this.filteredGroupedSchedule).filter(([name]) =>
          name.toLowerCase().includes(query),
        ),
      );
    },
    activeSchoolYearDisplay() {
      if (!this.activeSchoolYear) return "";

      return `${this.activeSchoolYear.school_year_name} - ${
        this.activeSchoolYear.semester === 1
          ? "1st Semester"
          : this.activeSchoolYear.semester === 2
          ? "2nd Semester"
          : "Summer"
      }`;
    },
  },

  watch: {
    activeSchoolYear: {
      handler(newValue, oldValue) {
        // Skip initial watcher execution
        if (!oldValue || !newValue) return;

        this.fetchFinalSchedules();
      },
      deep: true,
    },

    selectedInstituteId() {
      this.filterSchedules();
      this.selectedProgramId = "";
    },

    selectedProgramId() {
      this.filterSchedules();
    },
  },

  methods: {
    refreshCardsAfterDrop() {
      // 1. Rebuild faculty grouping from the latest schedules
      this.groupedSchedule = this.groupByInstructor(this.finalSchedules);

      // 2. Preserve the current comparison view
      if (this.showCompareView) {
        this.refreshCompareView();
      } else {
        this.filteredGroupedSchedule = {
          ...this.groupedSchedule,
        };
      }

      // 3. Rebuild conflict and rendering indexes
      this.buildScheduleIndex();

      // 4. Rebuild join index
      this.buildJoinIndex();

      // 5. Clear stale drag and tooltip states
      this.clearDragState();

      this.scheduleTooltipVisible = false;
      this.tooltipItem = null;
    },
    clearDragState() {
      this.isDragging = false;
      this.draggedRecord = null;
      this.dragRecords = [];
      this.dragPreview = {
        instructor: null,
        day: null,
        start: null,
      };
      this.dragConflictMap = {};
      this.conflictPreview = [];
      this.lastDragCellKey = null;
      this.pendingDragTarget = null;

      this.scheduleTooltipVisible = false;
      this.tooltipItem = null;
    },
    handleScheduleClick(item) {
      if (!item) return;

      // Single click: highlight the entire related schedule group
      this.handleGroupSelection(item);

      // Reset click counter and timer
      this.clickCount = 0;
      clearTimeout(this.clickTimer);
    },
    clearScheduleSelection() {
      this.selectedDragGroup = [];
      this.dragRecords = [];
      this.draggedRecord = null;
      this.dragPreview = {
        instructor: null,
        day: null,
        start: null,
      };
      this.dragConflictMap = {};
      this.conflictPreview = [];
      this.dragGroupMode = false;

      this.clickCount = 0;
      clearTimeout(this.clickTimer);
    },
    isTemporaryGrouped(item) {
      const groupId = this.temporaryGroups[item.id];

      if (!groupId) return false;

      return (
        Object.values(this.temporaryGroups).filter((id) => id === groupId)
          .length > 1
      );
    },
    getTemporaryGroupCount(item) {
      const group = this.temporaryGroups[item.id];

      if (!group) return 1;

      return Object.values(this.temporaryGroups).filter((g) => g === group)
        .length;
    },
    getScheduleGroups(slot, day, instructor) {
      const schedules = this.filteredGroupedSchedule[instructor] || [];

      const visible = schedules.filter((s) => {
        if (s.day !== day) return false;

        const start = Number(s.start_hour);
        const end = start + Number(s.duration);

        return end > slot.start && start < slot.end;
      });

      const groups = {};

      visible.forEach((schedule) => {
        const key = this.temporaryGroups[schedule.id] || schedule.id;

        if (!groups[key]) {
          groups[key] = [];
        }

        groups[key].push(schedule);
      });

      return Object.values(groups);
    },
    handleDoubleClick(item) {
      // If already joined -> unjoin
      if (item.is_joined) {
        this.handleUnjoin(item);
        return;
      }

      // Otherwise group Lecture/Lab
      this.handleGroupSelection(item);
    },
    isGroupSelected(item) {
      return this.selectedDragGroup.some((r) => r.id === item.id);
    },
    handleGroupSelection(record) {
      // this.selectedDragGroup = this.finalSchedules.filter(
      //   (s) =>
      //     s.faculty_id === record.faculty_id &&
      //     s.class_id === record.class_id &&
      //     s.course_code === record.course_code,
      // );
      this.selectedDragGroup = this.finalSchedules
        .filter(
          (s) =>
            s.faculty_id === record.faculty_id &&
            s.class_id === record.class_id &&
            s.course_code === record.course_code,
        )
        .sort((a, b) => Number(a.start_hour) - Number(b.start_hour));
    },
    scheduleHoverStart(event, item) {
      clearTimeout(this.hoverTimer);

      this.hoverTimer = setTimeout(() => {
        this.showScheduleTooltip(event, item);
      }, 150); // delay
    },

    scheduleHoverEnd() {
      clearTimeout(this.hoverTimer);
      this.hideScheduleTooltip();
    },
    refreshCompareView() {
      if (!this.showCompareView) return;

      this.filteredGroupedSchedule = {
        [this.compareInstructorA]:
          this.groupedSchedule[this.compareInstructorA] || [],

        [this.compareInstructorB]:
          this.groupedSchedule[this.compareInstructorB] || [],
      };
    },
    handleDrop(event, instructor, day, slotStart) {
      if (!this.showCompareView) {
        toast.info("Enable Compare Faculty first.");
        return;
      }

      this.onDrop(event, instructor, day, slotStart);
    },
    applyActiveYearFilter(schedules) {
      if (!this.activeSchoolYear) return schedules;

      return schedules.filter(
        (s) =>
          Number(s.school_year_id) ===
            Number(this.activeSchoolYear.school_year_id) &&
          Number(s.semester) === Number(this.activeSchoolYear.semester),
      );
    },

    canEditSchedule(schedule) {
      if (!schedule) return false;

      // Program Chairperson
      if (this.user.role === "Program Chairperson") {
        return (
          Number(schedule.class_program_id) === Number(this.user.program_id) &&
          Number(schedule.class_institute_id) === Number(this.user.institute_id)
        );
      }

      // Department Chairperson
      else if (this.user.role === "Department Chairperson") {
        const currentProgramId = Number(this.user.program_id);

        const currentDepartmentId = Number(
          this.user.department?.department_id ?? this.user.department_id,
        );

        const facultyProgramId = Number(schedule.faculty_program_id);
        const facultyDepartmentId = Number(schedule.faculty_department_id);
        const classProgramId = Number(schedule.class_program_id);

        // Must have a valid department matching the logged-in user
        const sameDepartment =
          Number.isFinite(currentDepartmentId) &&
          currentDepartmentId > 0 &&
          facultyDepartmentId === currentDepartmentId;

        // Existing rule: can edit faculty from the same department
        // when the class belongs to a different program
        if (
          sameDepartment &&
          facultyProgramId === currentProgramId &&
          classProgramId !== currentProgramId
        ) {
          return true;
        }

        // NEW RULE: Allow editing when the class program
        // is different from the faculty's home program
        else if (sameDepartment && classProgramId !== facultyProgramId) {
          return true;
        }

        // Otherwise, keep the schedule disabled
        return false;
      }

      // Coordinator
      else if (this.user.role === "Coordinator") {
        const coordinatorBranchId = Number(this.user.college_branch_id);
        const scheduleBranchId = Number(schedule.college_branch_id);

        return (
          Number.isFinite(coordinatorBranchId) &&
          coordinatorBranchId > 0 &&
          scheduleBranchId === coordinatorBranchId
        );
      }

      // Other roles
      return true;
    },

    async fetchCollegeBranch() {
      const store = useFetchDataStore();
      await store.fetchCollegeBranch();

      this.collegeBranches = store.collegeBranches || [];
    },
    getCollegeBranchName(branchId) {
      const branch = this.collegeBranches.find(
        (b) => Number(b.college_branch_id) === Number(branchId),
      );

      return branch ? branch.college_branch_name : `Branch ${branchId}`;
    },
    buildJoinIndex() {
      const index = {};

      this.finalSchedules.forEach((r) => {
        const year = r.set_name?.split(" ")[0] || "";

        const key = `${r.course_code}|${r.type}|${r.semester}|${year}`;

        if (!index[key]) index[key] = [];
        index[key].push(r);
      });

      this.joinIndex = index;
    },

    rebuildAllIndexes() {
      let schedules = [...(this.finalSchedules || [])];

      const currentDepartmentId =
        this.user?.department?.department_id ?? this.user?.department_id;

      if (this.user?.role === "Department Chairperson") {
        if (currentDepartmentId == null) {
          schedules = [];
        } else {
          schedules = schedules.filter(
            (schedule) =>
              schedule.faculty_department_id != null &&
              Number(schedule.faculty_department_id) ===
                Number(currentDepartmentId),
          );
        }
      }

      this.groupedSchedule = this.groupByInstructor(schedules);
      this.filteredGroupedSchedule = { ...this.groupedSchedule };

      this.buildScheduleIndex();
      this.buildJoinIndex();
    },

    handleUnjoin(record) {
      if (!record.is_joined || !record.join_group_id) return;

      // Show modal instead of alert
      this.unjoinTargetRecord = record;
      this.unjoinModalVisible = true;
    },

    async confirmUnjoin() {
      if (!this.unjoinTargetRecord) return;

      const record = this.unjoinTargetRecord;

      // Get all records in the same join group
      const groupRecords = this.finalSchedules.filter(
        (r) => r.join_group_id === record.join_group_id,
      );

      try {
        await Promise.all(
          groupRecords.map((r) =>
            axios.patch(
              `${process.env.VUE_APP_API_BASE_URL}/final-generated-class-schedule/${r.id}`,
              {
                is_joined: false,
                join_group_id: null,
                joined_with: [],
              },
            ),
          ),
        );

        // Update local state
        this.finalSchedules = this.finalSchedules.map((r) => {
          if (r.join_group_id === record.join_group_id) {
            return {
              ...r,
              is_joined: false,
              join_group_id: null,
              joined_with: [],
            };
          }
          return r;
        });

        this.groupedSchedule = this.groupByInstructor(this.finalSchedules);
        this.filteredGroupedSchedule = { ...this.groupedSchedule };
        this.rebuildAllIndexes();
        // ✅ Automatically update global join mode if no more joined records
        const anyJoined = this.finalSchedules.some((r) => r.is_joined);
        this.isJoined = anyJoined;

        toast.success("Schedules successfully unjoined!");
      } catch (err) {
        console.error(err);
        toast.error("Failed to unjoin schedules.");
      } finally {
        this.unjoinModalVisible = false;
        this.unjoinTargetRecord = null;
      }
    },

    cancelUnjoin() {
      this.unjoinModalVisible = false;
      this.unjoinTargetRecord = null;
    },
    async confirmJoin() {
      if (!this.pendingJoinRecord || !this.pendingJoinTargets.length) return;

      const baseRecord = this.pendingJoinRecord;

      // Helper function to determine if two schedules can join
      const canJoin = (a, b) => {
        if (!a || !b) return false;

        const baseSet = a.set_name?.split(" ")[0];
        const targetSet = b.set_name?.split(" ")[0];
        const modeCompatible = a.mode?.toLowerCase() === b.mode?.toLowerCase();

        return (
          a.id !== b.id &&
          a.course_code === b.course_code &&
          a.type === b.type &&
          a.semester === b.semester &&
          baseSet === targetSet &&
          Number(a.class_size) < 30 &&
          Number(b.class_size) < 30 &&
          modeCompatible &&
          !b.is_joined
        );
      };

      // 🔥 STEP 1: Filter only truly joinable targets
      const validTargets = this.pendingJoinTargets.filter((target) =>
        canJoin(baseRecord, target),
      );

      if (!validTargets.length) {
        toast.error("No valid schedules to join based on the rules.");
        this.resetJoinState();
        return;
      }

      // 🔥 STEP 2: Combine schedules (base + valid targets)
      const allToJoin = [baseRecord, ...validTargets];

      const finalMode = baseRecord.mode?.toLowerCase();
      const joinGroupId = baseRecord.id;
      const joinedIds = allToJoin.map((s) => s.id);
      const totalStudents = allToJoin.reduce(
        (sum, s) => sum + Number(s.class_size || 0),
        0,
      );

      allToJoin.forEach((s) => {
        s.day = baseRecord.day;
        s.start_hour = baseRecord.start_hour;
        s.duration = baseRecord.duration;
        s.mode = finalMode;

        if (finalMode === "face to face") {
          s.room_id = baseRecord.room_id || null;
          s.room_name = baseRecord.room_name || null;
          s.room_capacity = baseRecord.room_capacity || null;
          s.room_type = baseRecord.room_type || null;
        } else {
          s.room_id = null;
          s.room_name = null;
          s.room_capacity = null;
          s.room_type = null;
        }

        s.join_group_id = joinGroupId;
        s.is_joined = true;
        s.joined_with = joinedIds.filter((id) => id !== s.id);
      });

      try {
        await Promise.all(
          allToJoin.map((s) =>
            axios.patch(
              `${process.env.VUE_APP_API_BASE_URL}/final-generated-class-schedule/${s.id}`,
              {
                day: s.day,
                start_hour: s.start_hour,
                duration: s.duration,
                mode: s.mode,
                room_id: s.room_id,
                room_name: s.room_name,
                room_capacity: s.room_capacity,
                room_type: s.room_type,
                join_group_id: s.join_group_id,
                is_joined: s.is_joined,
                joined_with: s.joined_with,
              },
            ),
          ),
        );

        toast.success(
          `Classes successfully joined! Total students: ${totalStudents}`,
        );
        this.rebuildAllIndexes();
        await this.fetchFinalSchedules();
      } catch (error) {
        console.error(error);
        toast.error("Failed to save joined schedules.");
      }

      this.resetJoinState();
    },
    cancelJoin() {
      this.resetJoinState();
    },
    resetJoinState() {
      this.pendingJoinRecord = null;
      this.pendingJoinTargets = [];
      this.joinValidationModalVisible = false;
    },
    async saveScheduleMove(record) {
      try {
        await axios.patch(
          `${process.env.VUE_APP_API_BASE_URL}/final-generated-class-schedule/${record.id}`,
          {
            faculty_id: record.faculty_id,
            faculty_name: record.faculty_name,
            day: record.day,
            start_hour: record.start_hour,
            duration: record.duration,
            room_id: record.room_id,
            room_name: record.room_name,
            mode: record.mode,
            type: record.type,
          },
        );

        // toast.success("Schedule moved successfully!");
        await this.fetchFinalSchedules();
      } catch (error) {
        console.error(error);
        toast.error("Failed to save schedule.");
      }
    },
    getJoinableSchedules(baseRecord) {
      if (!baseRecord) return [];

      const year = baseRecord.set_name?.split(" ")[0] || "";
      const key = `${baseRecord.course_code}|${baseRecord.type}|${baseRecord.semester}|${year}`;

      const possible = this.joinIndex[key] || [];

      const baseMode = baseRecord.mode?.toLowerCase();

      return possible.filter((r) => {
        if (r.id === baseRecord.id) return false;
        if (r.is_joined) return false;

        if (Number(r.class_size) >= 30) return false;
        if (Number(baseRecord.class_size) >= 30) return false;

        if (r.mode?.toLowerCase() !== baseMode) return false;

        return true;
      });
    },
    canJoin(recordA, recordB) {
      if (!recordA || !recordB) return false;

      // Use full set_name (year + section) as group identifier
      const getGroupId = (set_name) => set_name?.trim() || "";

      const baseGroup = getGroupId(recordA.set_name);
      const targetGroup = getGroupId(recordB.set_name);

      // Both classes must be below 30 students
      const classSizeCheck =
        Number(recordA.class_size) < 30 && Number(recordB.class_size) < 30;

      // Must be the same mode to join
      const sameMode =
        recordA.mode?.toLowerCase() === recordB.mode?.toLowerCase();

      return (
        recordA.id !== recordB.id &&
        recordA.course_code === recordB.course_code &&
        recordA.type === recordB.type && // Lecture ↔ Lecture, Lab ↔ Lab
        recordA.semester === recordB.semester &&
        baseGroup === targetGroup && // Only same class/set
        classSizeCheck &&
        sameMode && // ✅ Ensure modes match exactly
        !recordB.is_joined // cannot join already joined
      );
    },
    getConflictsForDrag(record, targetInstructor, targetDay, targetStartHour) {
      const dragRecords =
        this.dragRecords.length > 0
          ? this.dragRecords
          : this.selectedDragGroup.length
          ? this.selectedDragGroup
          : [record];

      let conflicts = [];

      dragRecords.forEach((schedule) => {
        const targetFaculty =
          (this.groupedSchedule[targetInstructor] || [])[0] ||
          (this.finalSchedules || []).find(
            (item) => item.faculty_name === targetInstructor,
          );

        const preview = {
          ...schedule,
          faculty_id: targetFaculty?.faculty_id ?? schedule.faculty_id,
          faculty_name: targetInstructor,
          day: targetDay,
          start_hour: Number(targetStartHour),
        };

        conflicts.push(...this.getConflictingRecords(preview));
      });

      return conflicts;
    },
    async showScheduleTooltip(event, item) {
      if (!event || !item) return;

      this.tooltipPositionReady = false;
      this.tooltipItem = item;
      this.scheduleTooltipVisible = true;

      await this.$nextTick();

      // Handle Vue refs inside v-for
      const tooltipRef = this.$refs.scheduleTooltip;

      const tooltip = Array.isArray(tooltipRef)
        ? tooltipRef.find((el) => el instanceof HTMLElement)
        : tooltipRef;

      if (!tooltip || typeof tooltip.getBoundingClientRect !== "function") {
        return;
      }

      const rect = tooltip.getBoundingClientRect();

      const screenWidth = window.innerWidth;
      const screenHeight = window.innerHeight;

      const padding = 12;
      const gap = 12;

      const mouseX = event.clientX;
      const mouseY = event.clientY;

      const tooltipWidth = rect.width;
      const tooltipHeight = rect.height;

      // Horizontal positioning
      let x = mouseX + 15;

      if (x + tooltipWidth > screenWidth - padding) {
        x = mouseX - tooltipWidth - 15;
      }

      x = Math.max(padding, Math.min(x, screenWidth - tooltipWidth - padding));

      // Vertical positioning
      let y = mouseY + gap;

      // Display above if insufficient space below
      if (y + tooltipHeight > screenHeight - padding) {
        y = mouseY - tooltipHeight - gap;
      }

      // Keep tooltip inside viewport
      y = Math.max(
        padding,
        Math.min(y, screenHeight - tooltipHeight - padding),
      );

      this.tooltipX = x;
      this.tooltipY = y;

      this.tooltipPositionReady = true;
    },

    hideScheduleTooltip() {
      this.scheduleTooltipVisible = false;
      this.tooltipPositionReady = false;
      this.tooltipItem = null;
    },
    getConflictingRecords(record) {
      if (!record || record.start_hour == null || !record.duration) return [];

      const recordStart = Number(record.start_hour);
      const recordEnd = recordStart + Number(record.duration);

      const sourceSchedules =
        this.scheduleIndex.byDay?.[record.day] ||
        (this.allSchedulesForConflict?.length
          ? this.allSchedulesForConflict
          : this.finalSchedules || []
        ).filter((r) => r?.day === record.day);

      return sourceSchedules
        .filter((r) => {
          if (!r) return false;

          if (
            (record.id && r.id === record.id) ||
            (record.tempId && r.tempId === record.tempId)
          ) {
            return false;
          }

          if (
            record.join_group_id &&
            r.join_group_id &&
            record.join_group_id === r.join_group_id
          ) {
            return false;
          }

          if (r.day !== record.day) return false;

          const rStart = Number(r.start_hour);
          const rEnd = rStart + Number(r.duration);

          const overlaps =
            Math.max(recordStart, rStart) < Math.min(recordEnd, rEnd);

          if (!overlaps) return false;

          const sameFaculty =
            (r.faculty_id &&
              record.faculty_id &&
              Number(r.faculty_id) === Number(record.faculty_id)) ||
            r.faculty_name?.trim().toLowerCase() ===
              record.faculty_name?.trim().toLowerCase();

          const sameRoom =
            record.mode?.toLowerCase() === "face to face" &&
            r.mode?.toLowerCase() === "face to face" &&
            Number(r.room_id) === Number(record.room_id);

          const sameClass = Number(r.class_id) === Number(record.class_id);

          const sameOnlineSection =
            record.mode?.toLowerCase() === "online" &&
            r.mode?.toLowerCase() === "online" &&
            r.set_name === record.set_name &&
            Number(r.program_id) === Number(record.program_id) &&
            Number(r.college_branch_id) === Number(record.college_branch_id);

          return sameFaculty || sameRoom || sameClass || sameOnlineSection;
        })
        .map((r) => {
          const reasons = [];

          if (
            (record.faculty_id &&
              r.faculty_id &&
              Number(record.faculty_id) === Number(r.faculty_id)) ||
            record.faculty_name?.trim().toLowerCase() ===
              r.faculty_name?.trim().toLowerCase()
          ) {
            reasons.push(
              `Faculty "${
                r.faculty_name
              }" is already assigned from ${this.formatTime(
                r.start_hour,
              )} to ${this.formatTime(r.start_hour + Number(r.duration))}.`,
            );
          }

          if (
            record.mode?.toLowerCase() === "face to face" &&
            r.mode?.toLowerCase() === "face to face" &&
            Number(r.room_id) === Number(record.room_id)
          ) {
            reasons.push(
              `Room "${r.room_name}" is already occupied by ${r.course_code} (${
                r.program_code
              }-${r.set_name}) from ${this.formatTime(
                r.start_hour,
              )} to ${this.formatTime(r.start_hour + Number(r.duration))}.`,
            );
          }

          if (Number(r.class_id) === Number(record.class_id)) {
            reasons.push(
              `Section ${r.program_code}-${r.set_name} already has a class (${r.course_code}) scheduled during this time.`,
            );
          }

          if (
            record.mode?.toLowerCase() === "online" &&
            r.mode?.toLowerCase() === "online" &&
            r.set_name === record.set_name &&
            Number(r.program_id) === Number(record.program_id) &&
            Number(r.college_branch_id) === Number(record.college_branch_id)
          ) {
            reasons.push(
              `This online section (${r.program_code}-${r.set_name}) already has another online class during this time.`,
            );
          }

          // Multiple conflicts summary
          if (reasons.length > 1) {
            reasons.unshift(
              `This schedule has ${reasons.length} conflict${
                reasons.length > 1 ? "s" : ""
              }:`,
            );
          }

          return {
            ...r,
            reason: reasons.join("\n• "),
          };
        });
    },
    hasRoomConflict(record) {
      if (!record) return false;

      const cacheKey = record.id != null ? String(record.id) : null;
      if (
        cacheKey != null &&
        Object.prototype.hasOwnProperty.call(this.conflictStatusById, cacheKey)
      ) {
        return this.conflictStatusById[cacheKey];
      }

      return this.getConflictingRecords(record).length > 0;
    },
    openConflictModal(schedule) {
      this.selectedSchedule = schedule;

      this.conflictRecords = this.getConflictingRecords(schedule);

      this.conflictModalVisible = true;
    },
    closeConflictModal() {
      this.conflictModalVisible = false;
      this.conflictRecords = [];
      this.selectedSchedule = null;
    },

    toggleShowCompareSelection() {
      this.showCompareSelection = !this.showCompareSelection;
    },
    backFromCompare() {
      this.filteredGroupedSchedule = { ...this.groupedSchedule };
      this.compareInstructorA = "";
      this.compareInstructorB = "";
      this.showCompareView = false;
      this.showFacultyTable = false;
      this.showCompareSelection = false;
    },
    showCompareFacultyCards() {
      if (!this.compareInstructorA || !this.compareInstructorB) return;

      this.filteredGroupedSchedule = {
        [this.compareInstructorA]:
          this.groupedSchedule[this.compareInstructorA] || [],
        [this.compareInstructorB]:
          this.groupedSchedule[this.compareInstructorB] || [],
      };

      this.showFacultyTable = false;
      this.showCompareView = true;

      // ✅ RESET CARD PAGINATION
      this.currentCardPage = 1;
    },
    openEditInstructorModal(instructor) {
      // Send fresh copies of schedules to modal
      this.editInstructorData = (this.groupedSchedule[instructor] || []).map(
        (r) => ({
          ...r,
        }),
      );
      this.showEditModal = true;
    },
    handleModalSaved(updatedInstructorSchedules) {
      updatedInstructorSchedules.forEach((updated) => {
        const index = this.finalSchedules.findIndex((s) => s.id === updated.id);
        if (index > -1) {
          Object.assign(this.finalSchedules[index], updated); // reactive in place
        } else {
          this.finalSchedules.push(updated);
        }
      });

      // Only update groupedSchedule for affected instructors
      const affectedInstructors = Array.from(
        new Set(updatedInstructorSchedules.map((u) => u.faculty_name)),
      );
      affectedInstructors.forEach((inst) => {
        this.groupedSchedule[inst] = this.finalSchedules.filter(
          (s) => s.faculty_name === inst,
        );
      });

      // Update filteredGroupedSchedule only if necessary
      if (!this.showCompareView) {
        affectedInstructors.forEach((inst) => {
          this.filteredGroupedSchedule[inst] = this.groupedSchedule[inst];
        });
      }
    },
    handleDeletedSchedule(deletedId) {
      this.finalSchedules = this.finalSchedules.filter(
        (s) => s.id !== deletedId,
      );
      this.groupedSchedule = this.groupByInstructor(this.finalSchedules);
      this.filterSchedules();
    },
    closeEditInstructorModal() {
      this.showEditModal = false;
      this.editInstructorData = {};
    },

    isDragPreviewCell(instructor, day, slotStart) {
      if (
        !this.draggedRecord ||
        this.dragPreview.start === null ||
        this.dragPreview.start === undefined
      ) {
        return false;
      }

      const start = Number(this.dragPreview.start);
      const end = start + Number(this.draggedRecord.duration || 0);
      const cellStart = Number(slotStart);

      return (
        this.dragPreview.instructor === instructor &&
        this.dragPreview.day === day &&
        cellStart >= start &&
        cellStart < end
      );
    },

    isDragPreviewConflict() {
      return (
        !!this.draggedRecord &&
        Array.isArray(this.conflictPreview) &&
        this.conflictPreview.length > 0
      );
    },

    isDragPreviewConflictCell(instructor, day, slotStart) {
      if (
        !this.isDragPreviewCell(instructor, day, slotStart) ||
        !Array.isArray(this.conflictPreview) ||
        !this.conflictPreview.length
      ) {
        return false;
      }

      const previewStart = Number(this.dragPreview.start);
      const previewEnd =
        previewStart + Number(this.draggedRecord?.duration || 0);
      const cellStart = Number(slotStart);
      const cellEnd = cellStart + 0.5;

      return this.conflictPreview.some((conflict) => {
        const conflictStart = Number(conflict.start_hour);
        const conflictEnd = conflictStart + Number(conflict.duration || 0);
        const overlapStart = Math.max(previewStart, conflictStart);
        const overlapEnd = Math.min(previewEnd, conflictEnd);

        return (
          overlapStart < overlapEnd &&
          Math.max(cellStart, overlapStart) < Math.min(cellEnd, overlapEnd)
        );
      });
    },

    onDragOver(event, instructor, day, slotStart) {
      event.preventDefault();
      if (!this.draggedRecord) return;

      const start = Number(slotStart);
      const cellKey = `${instructor}|${day}|${start}`;

      // Browser fires dragover many times while the pointer stays in one cell.
      if (this.lastDragCellKey === cellKey) return;
      this.lastDragCellKey = cellKey;

      this.dragPreview = { instructor, day, start };
      this.pendingDragTarget = { instructor, day, start };

      // Coalesce rapid dragover events into one conflict calculation per frame.
      if (this.dragFramePending) return;
      this.dragFramePending = true;

      requestAnimationFrame(() => {
        this.dragFramePending = false;

        const target = this.pendingDragTarget;
        this.pendingDragTarget = null;

        if (!this.draggedRecord || !target) return;

        this.conflictPreview = this.getConflictsForDrag(
          this.draggedRecord,
          target.instructor,
          target.day,
          target.start,
        );
      });
    },
    onDragStart(event, record) {
      if (!this.showCompareView) {
        event.preventDefault();
        toast.info("Drag and drop is only available in Compare Faculty mode.");
        return;
      }

      if (this.isJoined && Number(record.class_size) >= 30) {
        event.preventDefault();
        return;
      }

      this.isDragging = true;

      // If grouped -> drag the whole group
      if (this.selectedDragGroup.length > 0) {
        // this.dragRecords = [...this.selectedDragGroup];
        this.dragRecords =
          this.selectedDragGroup.length > 0
            ? [...this.selectedDragGroup]
            : [record];
      } else {
        this.dragRecords = [record];
      }

      this.draggedRecord = record;
      this.dragPreview = {
        instructor: null,
        day: null,
        start: null,
      };
      this.conflictPreview = [];
      this.lastDragCellKey = null;
      this.pendingDragTarget = null;

      // Precompute red destination cells only for the faculty currently displayed
      // in Compare mode. Conflict lookup is already indexed by day.
      const nextConflictMap = {};
      const facultyNames = Object.keys(this.filteredGroupedSchedule || {});
      const draggedRecords = this.dragRecords.length
        ? this.dragRecords
        : [record];

      facultyNames.forEach((faculty) => {
        this.days.forEach((day) => {
          this.timeSlots.forEach((slot) => {
            const candidateStart = Number(slot.start);

            draggedRecords.forEach((schedule) => {
              const candidateEnd =
                candidateStart + Number(schedule.duration || 0);
              const targetFaculty =
                (this.groupedSchedule[faculty] || [])[0] ||
                (this.finalSchedules || []).find(
                  (item) => item.faculty_name === faculty,
                );

              const preview = {
                ...schedule,
                faculty_id: targetFaculty?.faculty_id ?? schedule.faculty_id,
                faculty_name: faculty,
                day,
                start_hour: candidateStart,
              };

              const conflicts = this.getConflictingRecords(preview);

              conflicts.forEach((conflict) => {
                const conflictStart = Number(conflict.start_hour);
                const conflictEnd =
                  conflictStart + Number(conflict.duration || 0);
                const overlapStart = Math.max(candidateStart, conflictStart);
                const overlapEnd = Math.min(candidateEnd, conflictEnd);

                if (overlapStart >= overlapEnd) return;

                this.timeSlots.forEach((conflictSlot) => {
                  const cellStart = Number(conflictSlot.start);
                  const cellEnd = Number(conflictSlot.end);

                  if (
                    Math.max(cellStart, overlapStart) <
                    Math.min(cellEnd, overlapEnd)
                  ) {
                    nextConflictMap[
                      `${faculty}-${day}-${conflictSlot.start}`
                    ] = true;
                  }
                });
              });
            });
          });
        });
      });

      this.dragConflictMap = nextConflictMap;

      this.scheduleTooltipVisible = false;
      this.tooltipItem = null;

      event.dataTransfer.effectAllowed = "move";
    },
    // onDragStart(event, record) {
    //   this.draggedRecord = record;

    //   if (this.selectedDragGroup.length) {
    //     this.dragRecords = [...this.selectedDragGroup];
    //   } else {
    //     this.dragRecords = [record];
    //   }
    //   this.isDragging = true;
    //   event.dataTransfer.effectAllowed = "move";
    //   if (!this.showCompareView) {
    //     event.preventDefault();
    //     toast.info("Drag and drop is only available in Compare Faculty mode.");
    //     return;
    //   }
    //   // Block large classes if Join is active
    //   if (this.isJoined && Number(record.class_size) >= 30) {
    //     toast.info(
    //       "Cannot move classes with 30 or more students when Join is active.",
    //     );
    //     event.preventDefault();
    //     return;
    //   }

    //   this.draggedRecord = { ...record };

    //   // ✅ Hide tooltip when dragging starts
    //   this.scheduleTooltipVisible = false;
    //   this.tooltipItem = null;

    //   event.dataTransfer.effectAllowed = "move";
    // },

    async onDrop(event, targetInstructor, targetDay, targetStartHour) {
      if (!this.showCompareView) {
        return;
      }
      if (!this.draggedRecord) return;

      // 🔒 BLOCK IF NO EDIT PERMISSION
      if (!this.canEditSchedule(this.draggedRecord)) {
        toast.error("This schedule is locked.");
        this.draggedRecord = null;
        return;
      }

      const baseRecord = this.draggedRecord;

      // 🔥 Join mode
      if (this.isJoined) {
        const joinable = this.getJoinableSchedules(baseRecord);

        if (joinable.length) {
          this.pendingJoinRecord = baseRecord;
          this.pendingJoinTargets = joinable;
          this.joinValidationModalVisible = true;
          this.draggedRecord = null;
          return;
        }
      }

      // Determine records to move (single or joined)
      // const recordsToMove =
      //   baseRecord.is_joined && baseRecord.join_group_id
      //     ? this.finalSchedules.filter(
      //         (r) => r.join_group_id === baseRecord.join_group_id,
      //       )
      //     : [baseRecord];
      const recordsToMove = this.dragRecords.length
        ? this.dragRecords
        : [baseRecord];
      // Preview records at new position
      const previewRecords = recordsToMove.map((r) => ({
        ...r,
        faculty_name: targetInstructor,
        day: targetDay,
        start_hour: Number(targetStartHour),
      }));

      // 🔥 Check conflicts using preview position
      // for (const preview of previewRecords) {
      //   const conflicts = this.getConflictingRecords(preview);

      //   if (conflicts.length) {
      //     this.selectedSchedule = preview;
      //     this.conflictRecords = conflicts;
      //     this.conflictModalVisible = true;
      //     this.draggedRecord = null;

      //     toast.error("Schedule conflict detected.");
      //     return;
      //   }
      // }
      for (const preview of previewRecords) {
        const conflicts = this.getConflictingRecords(preview);

        if (conflicts.length) {
          this.selectedSchedule = preview;
          this.conflictRecords = conflicts;
          this.conflictModalVisible = true;

          this.clearDragState();

          toast.error("Schedule conflict detected.");
          return;
        }
      }

      // Clear drag highlighting immediately after validation
      // Do not wait for the API request.
      this.clearDragState();
      const targetFaculty = this.finalSchedules.find(
        (s) => s.faculty_name === targetInstructor,
      );

      try {
        await Promise.all(
          recordsToMove.map((r) =>
            axios.patch(
              `${process.env.VUE_APP_API_BASE_URL}/final-generated-class-schedule/${r.id}`,
              {
                faculty_id: targetFaculty.faculty_id,
                faculty_name: targetInstructor,
                day: targetDay,
                start_hour: Number(targetStartHour),
                duration: r.duration,
                room_id: r.room_id,
                room_name: r.room_name,
                mode: r.mode,
                type: r.type,
              },
            ),
          ),
        );

        // Keep the global conflict source synchronized with the moved schedules.
        recordsToMove.forEach((moved) => {
          const globalRecord = this.allSchedulesForConflict.find(
            (schedule) => String(schedule.id) === String(moved.id),
          );
          if (globalRecord) {
            globalRecord.faculty_id = targetFaculty.faculty_id;
            globalRecord.faculty_name = targetInstructor;
            globalRecord.day = targetDay;
            globalRecord.start_hour = Number(targetStartHour);
          }
        });

        // update actual schedule in finalSchedules
        recordsToMove.forEach((moved) => {
          const realRecord = this.finalSchedules.find(
            (s) => String(s.id) === String(moved.id),
          );

          if (realRecord) {
            realRecord.faculty_id = targetFaculty.faculty_id;
            realRecord.faculty_name = targetInstructor;
            realRecord.day = targetDay;
            realRecord.start_hour = Number(targetStartHour);
          }
        });
        // Refresh faculty cards and conflict states after successful drop
        this.refreshCardsAfterDrop();

        toast.success("Schedule moved successfully");
      } catch (err) {
        console.error(err);
        toast.error("Failed to move schedule.");
      }
      this.selectedDragGroup = [];
      this.clearDragState();
      const groupId = Date.now();

      recordsToMove.forEach((record) => {
        this.temporaryGroups[record.id] = groupId;
      });
    },

    async loadFetchData() {
      const store = useFetchDataStore();
      await store.fetchPrograms();
      await store.fetchInstitutes();
      await store.fetchCourses();
      await store.fetchCollegeBranch();
      await store.fetchRawUsers();
      await store.fetchFacultyBranch();
    },

    backToFacultyTable() {
      this.filteredGroupedSchedule = this.groupedSchedule;
      this.showFacultyTable = true;
      this.currentPage = 1;
    },

    normalizeHour(hour) {
      const h = Number(hour);
      if (Number.isNaN(h)) return null;
      return h; // ✅ already 24-hour based
    },
    formatTime(h) {
      if (h == null) return "";
      const hour = Math.floor(h); // integer hour
      const minutes = Math.round((h - hour) * 60); // decimal -> minutes
      const period = hour >= 12 ? "PM" : "AM";
      const hour12 = hour % 12 || 12;
      const minutesStr = minutes.toString().padStart(2, "0");
      return `${hour12}:${minutesStr} ${period}`;
    },
    isStartingSlot(item, slot) {
      return item.start_hour >= slot.start && item.start_hour < slot.end;
    },
    getBlockTop(item, slotStart) {
      if (!item || item.start_hour == null) return 0;

      const start = Number(item.start_hour);

      // 30px per 30 minutes = 60px per hour
      return (start - Number(slotStart)) * 2 * this.timeSlotHeight;
    },
    getBlockHeight(item) {
      if (!item || !item.duration) return this.timeSlotHeight;

      // Each row represents 30 minutes.
      // Therefore, 1 hour = 2 rows.
      return Number(item.duration) * 2 * this.timeSlotHeight - 1;
    },
    filterSchedules() {
      let filtered = { ...this.groupedSchedule };

      if (this.selectedInstituteId) {
        filtered = Object.fromEntries(
          Object.entries(filtered).filter(([, schedules]) =>
            schedules.some(
              (s) =>
                String(s.institute_id) === String(this.selectedInstituteId),
            ),
          ),
        );
      }

      if (this.selectedProgramId) {
        filtered = Object.fromEntries(
          Object.entries(filtered).filter(([, schedules]) =>
            schedules.some(
              (s) => String(s.program_id) === String(this.selectedProgramId),
            ),
          ),
        );
      }

      this.filteredGroupedSchedule = filtered;
      this.currentPage = 1;
    },
    getScheduleForCell(slot, day, instructor) {
      // Only inspect schedules for this instructor and day.
      // This avoids scanning the instructor's full schedule for every calendar cell.
      const schedules =
        this.scheduleIndex.byInstructorDay?.[instructor]?.[day] ||
        (this.filteredGroupedSchedule[instructor] || []).filter(
          (item) => item.day === day,
        );
      const renderedGroups = new Set();
      const visible = [];

      for (const item of schedules) {
        const start = this.normalizeHour(item.start_hour);
        const end = start + Number(item.duration);
        if (!(end > slot.start && start < slot.end)) continue;

        // If joined, render only the first occurrence in the cell.
        if (item.is_joined && item.join_group_id) {
          if (renderedGroups.has(item.join_group_id)) continue;
          renderedGroups.add(item.join_group_id);
        }

        visible.push(item);
      }

      return visible;
    },
    getTypeColor(room_type) {
      if (!room_type) return "bg-green-100 border-green-400";
      const normalized = room_type.toLowerCase();
      if (normalized === "laboratory" || normalized === "lab") {
        return "bg-blue-200 border-blue-400";
      }
      return "bg-green-200 border-green-400";
    },

    viewFacultySchedule(instructor) {
      this.filteredGroupedSchedule = {
        [instructor]: this.groupedSchedule[instructor],
      };
      this.showFacultyTable = false;
    },

    changePage(page) {
      if (page >= 1 && page <= this.totalPages) this.currentPage = page;
    },

    async fetchUser() {
      try {
        const res = await axios.get(
          `${process.env.VUE_APP_API_BASE_URL}/auth/me`,
          {
            withCredentials: true,
          },
        );
        this.user = res.data || {};
      } catch {
        this.user = {};
      }
    },
    buildScheduleIndex() {
      const index = {
        byDay: {},
        byFaculty: {},
        byRoom: {},
        byClass: {},
        byInstructorDay: {},
      };

      // Conflict checks must include every schedule in the active school year/semester,
      // not only the currently visible faculty cards.
      const conflictSchedules = this.allSchedulesForConflict?.length
        ? this.allSchedulesForConflict
        : this.finalSchedules || [];

      conflictSchedules.forEach((r) => {
        if (!r) return;

        if (!index.byDay[r.day]) index.byDay[r.day] = [];
        index.byDay[r.day].push(r);

        const facultyKey = r.faculty_id ?? r.faculty_name;
        if (facultyKey != null) {
          if (!index.byFaculty[facultyKey]) index.byFaculty[facultyKey] = [];
          index.byFaculty[facultyKey].push(r);
        }

        if (r.room_id != null) {
          if (!index.byRoom[r.room_id]) index.byRoom[r.room_id] = [];
          index.byRoom[r.room_id].push(r);
        }

        if (r.class_id != null) {
          if (!index.byClass[r.class_id]) index.byClass[r.class_id] = [];
          index.byClass[r.class_id].push(r);
        }
      });

      // Rendering index follows the active view (all cards or the two compare cards).
      Object.entries(this.filteredGroupedSchedule || {}).forEach(
        ([instructor, schedules]) => {
          const byDay = {};
          (schedules || []).forEach((schedule) => {
            if (!byDay[schedule.day]) byDay[schedule.day] = [];
            byDay[schedule.day].push(schedule);
          });
          index.byInstructorDay[instructor] = byDay;
        },
      );

      this.scheduleIndex = index;

      // Cache card conflict states once per index rebuild instead of running
      // conflict scans repeatedly from multiple template bindings on every render.
      const conflictStatus = {};
      (this.finalSchedules || []).forEach((schedule) => {
        if (schedule?.id == null) return;
        conflictStatus[String(schedule.id)] =
          this.getConflictingRecords(schedule).length > 0;
      });
      this.conflictStatusById = conflictStatus;
    },

    async fetchClassSections() {
      try {
        const { data } = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/class/get-classes",
        );

        // classes under current user's institute/program
        this.sections = data.filter((cls) => {
          return (
            Number(cls.program_id) === Number(this.user.program_id) &&
            Number(cls.program?.institute_id) === Number(this.user.institute_id)
          );
        });
      } catch (err) {
        console.error(err);
      }
    },

    async fetchFinalSchedules() {
      this.loading = true;
      this.error = null;

      this.finalSchedules = [];
      this.groupedSchedule = {};
      this.filteredGroupedSchedule = {};

      try {
        // ================================
        // FETCH SCHEDULES
        // ================================
        const { data: schedulesData } = await axios.get(
          process.env.VUE_APP_API_BASE_URL +
            "/final-generated-class-schedule/get-all-final-schedules",
          { withCredentials: true },
        );

        // ================================
        // FETCH CLASS SECTIONS
        // ================================
        const { data: classSections } = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/class/get-classes",
          { withCredentials: true },
        );
        const store = useFetchDataStore();
        const rawUsers = store.rawusers || [];
        let schedules = schedulesData || [];

        if (this.activeSchoolYear) {
          schedules = schedules.filter(
            (s) =>
              String(s.school_year).trim() ===
                String(this.activeSchoolYear.school_year_name).trim() &&
              Number(s.semester) === Number(this.activeSchoolYear.semester),
          );
        }

        // GLOBAL DATA FOR CONFLICT CHECKING
        this.allSchedulesForConflict = schedules.map((s) => ({ ...s }));
        // ================================
        // CLASS MAP
        // ================================
        const classMap = {};

        classSections.forEach((cls) => {
          classMap[Number(cls.class_id)] = cls;
        });

        // ================================
        // ATTACH CLASS / PROGRAM INFO
        // ================================
        schedules = schedules.map((s) => {
          const cls = classSections.find(
            (c) => Number(c.class_id) === Number(s.class_id),
          );
          const faculty = rawUsers.find(
            (u) => Number(u.id) === Number(s.faculty_id),
          );
          return {
            ...s,

            classInfo: cls || null,

            // Class owner (KEEP THESE)
            class_program_id: cls?.program_id || null,
            class_institute_id: cls?.program?.institute_id || null,

            display_program_code: cls?.program?.program_code || "No Program",

            display_program_name: cls?.program?.program_name || "No Program",

            display_institute_name:
              cls?.program?.institute?.institute_name || "No Institute",

            display_institute_code:
              cls?.program?.institute?.institute_code || "",

            // Faculty home department
            faculty_department_id:
              faculty?.department?.department_id ??
              faculty?.department_id ??
              null,

            // Faculty home program (NEW)
            faculty_program_id: faculty?.program?.program_id || null,
            // Faculty Home Program

            faculty_program_code: faculty?.program?.program_code
              ? faculty?.department?.department_name
                ? `${faculty.program.program_code} - ${faculty.department.department_name}`
                : faculty.program.program_code
              : faculty?.department?.department_name || "No Department",

            faculty_program_name:
              faculty?.program?.program_name || "No Program",

            faculty_institute_id: faculty?.institute?.institute_id || null,

            faculty_institute_name:
              faculty?.institute?.institute_name || "Unknown Institute",

            faculty_institute_code: faculty?.institute?.institute_code || "",

            set_name: cls?.set_name || s.set_name,

            class_size: cls?.class_size || s.class_size,
          };
        });

        // ================================
        // PROGRAM CHAIRPERSON
        // ================================

        if (this.user.role === "Program Chairperson") {
          const visibleFacultyIds = [
            ...new Set(
              schedules
                .filter((s) => {
                  const teachesMyClass =
                    Number(s.class_program_id) ===
                      Number(this.user.program_id) &&
                    Number(s.class_institute_id) ===
                      Number(this.user.institute_id);

                  const belongsToMyProgram =
                    Number(s.faculty_program_id) ===
                      Number(this.user.program_id) &&
                    Number(s.faculty_institute_id) ===
                      Number(this.user.institute_id);

                  return teachesMyClass || belongsToMyProgram;
                })
                .map((s) => s.faculty_id),
            ),
          ];

          schedules = schedules.filter((s) =>
            visibleFacultyIds.includes(s.faculty_id),
          );
        }
        // ================================
        // DEPARTMENT CHAIRPERSON
        // Match logged-in user's department
        // with the faculty department in final schedules
        // ================================
        else if (this.user.role === "Department Chairperson") {
          const currentDepartmentId =
            this.user.department?.department_id ?? this.user.department_id;

          if (currentDepartmentId == null) {
            schedules = [];
          } else {
            schedules = schedules.filter((schedule) => {
              return (
                schedule.faculty_department_id != null &&
                Number(schedule.faculty_department_id) ===
                  Number(currentDepartmentId)
              );
            });
          }
        }
        // ================================
        // COORDINATOR
        // Show schedules of faculty assigned
        // to the coordinator's college branch
        // ================================
        else if (this.user.role === "Coordinator") {
          const currentBranchId = Number(this.user.college_branch_id);
          const store = useFetchDataStore();
          const facultyBranchRecords = store.faculty_branch || [];

          if (!Number.isFinite(currentBranchId) || currentBranchId <= 0) {
            schedules = [];
          } else {
            // Get faculty user IDs assigned to the coordinator's branch
            const facultyIdsInBranch = new Set(
              facultyBranchRecords
                .filter(
                  (fb) =>
                    Number(fb.collegeBranch?.college_branch_id) ===
                    currentBranchId,
                )
                .map((fb) => Number(fb.user?.id))
                .filter((id) => Number.isFinite(id)),
            );

            // Keep schedules belonging to those faculty members
            schedules = schedules.filter((schedule) =>
              facultyIdsInBranch.has(Number(schedule.faculty_id)),
            );
          }
        }

        this.finalSchedules = schedules;

        this.buildScheduleIndex();
        this.buildJoinIndex();
        this.rebuildAllIndexes();
        this.changePage(1);
      } catch (err) {
        this.error = err.message || "Failed to fetch final schedules";
        console.error(err);
      } finally {
        this.loading = false;
      }
    },
    // Keep your existing groupByInstructor method
    groupByInstructor(schedules) {
      return schedules.reduce((acc, s) => {
        const instructor = s.faculty_name || "Unknown Faculty";
        if (!acc[instructor]) acc[instructor] = [];
        acc[instructor].push(s);
        return acc;
      }, {});
    },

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
  },
  async mounted() {
    // Keep the loading state visible throughout page initialization.
    this.loading = true;
    await this.$nextTick();

    try {
      await this.fetchUser();
      await this.fetchClassSections();
      await this.loadFetchData();
      await this.fetchSchoolYears();
      await this.fetchCollegeBranch();

      // Get active school year
      this.activeSchoolYear = eventBus.data || null;

      // Fetch schedules once. fetchFinalSchedules manages loading for this request.
      await this.fetchFinalSchedules();

      // Listen for active school year changes
      this.stopEventBus = eventBus.on(async (newYear) => {
        console.log("NEW ACTIVE YEAR:", newYear);

        this.activeSchoolYear = { ...newYear };

        await this.fetchFinalSchedules();
      });
    } catch (error) {
      console.error("Failed to initialize Faculty Schedule:", error);
    } finally {
      // Also hide loading if initialization fails before schedules are fetched.
      this.loading = false;
    }
  },
};
</script>

<style scoped>
.schedule-dragging {
  animation: clothGrab 180ms ease-out forwards;

  box-shadow: 0 25px 50px rgba(0, 0, 0, 0.2), 0 10px 25px rgba(0, 0, 0, 0.12);

  cursor: grabbing;
  z-index: 9999 !important;
}

@keyframes clothGrab {
  0% {
    transform: scale(1);
  }

  40% {
    transform: scaleX(1.03) scaleY(0.97);
  }

  100% {
    transform: scale(1.06) rotate(-2deg);
  }
}
</style>
