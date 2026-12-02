<template>
  <div v-if="isTable">
    <div class="table-container">
      <!-- Controls -->
      <div class="table-controls">
        <!-- Items per page -->
        <div class="per-page-container">
          <div class="select-wrapper">
            <select
              v-model.number="itemsPerPage"
              class="select-input"
              @change="changePage(1)"
            >
              <option :value="10">10</option>
              <option :value="15">15</option>
              <option :value="20">20</option>
              <option :value="50">50</option>
            </select>

            <div
              class="absolute inset-y-0 right-3 flex items-center pointer-events-none text-green-700"
            >
              <svg
                class="w-4 h-4"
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
          </div>

          <span class="text-sm font-medium">Per page</span>
        </div>

        <!-- Search and Add -->
        <div class="flex flex-wrap gap-2">
          <div class="search-wrapper">
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Search school year, semester..."
              class="search-input"
              @input="changePage(1)"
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

          <button type="button" @click="toggleAdd" class="btn-add">
            <div class="btn-add-icon">
              <icon name="plus" />
            </div>
            <span class="btn-add-text">Add Generation Settings</span>
          </button>
        </div>
      </div>

      <!-- Table -->
      <div class="w-full mt-3 rounded-xl border bg-white overflow-visible">
        <table class="min-w-full text-sm text-gray-700 border-collapse">
          <thead
            class="bg-defaultGreen text-white sticky top-0 z-10 tracking-wide"
          >
            <tr>
              <th class="px-4 py-3 text-left">School Year</th>
              <th class="px-4 py-3 text-center">Semester</th>
              <th class="px-4 py-3 text-center">Schedule Hours</th>
              <th class="px-4 py-3 text-center">Days</th>
              <th class="px-4 py-3 text-center">Status</th>
              <th class="px-4 py-3 text-center w-[10%]">Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="setting in paginatedData"
              :key="setting.id"
              class="hover:bg-green-50 transition-all border-t"
            >
              <!-- School Year -->
              <td class="px-4 py-3">
                <div class="">
                  {{ setting.school_year }}
                </div>
              </td>

              <!-- Semester -->
              <td class="px-4 py-3 text-center">
                <span class="">
                  {{ getSemesterLabel(setting.semester) }}
                </span>
              </td>

              <!-- Schedule Hours -->
              <td class="px-4 py-3 text-center">
                <div class="">
                  {{ formatHour(setting.start_hour) }}
                  -
                  {{ formatHour(setting.end_hour) }}
                </div>
              </td>
              <td class="px-4 py-3 text-center">
                <div class="flex flex-wrap items-center justify-center gap-1.5">
                  <span
                    v-for="day in setting.allowed_days || []"
                    :key="day"
                    class="inline-flex items-center rounded-full border border-emerald-200 px-2.5 py-1 text-[10px] font-semibold text-emerald-700"
                  >
                    {{ day.slice(0, 3) }}
                  </span>
                </div>
              </td>
              <!-- Status -->
              <td class="px-4 py-3 text-center">
                <span
                  :class="
                    setting.is_active
                      ? 'border-emerald-200 bg-emerald-50 text-emerald-700'
                      : 'border-slate-200 bg-slate-100 text-slate-600'
                  "
                  class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold"
                >
                  <span
                    class="h-1.5 w-1.5 rounded-full"
                    :class="
                      setting.is_active ? 'bg-emerald-500' : 'bg-slate-400'
                    "
                  ></span>

                  {{ setting.is_active ? "Active" : "Inactive" }}
                </span>
              </td>

              <!-- Actions -->
              <td
                class="px-4 py-3 relative"
                :class="{
                  'z-50': openActionMenuId === setting.id,
                }"
              >
                <div
                  class="px-4 py-1 flex items-center justify-center relative"
                >
                  <div class="per-page-container">
                    <!-- See Details -->
                    <button class="btn-see-details" @click="viewRules(setting)">
                      See Details
                    </button>

                    <!-- Three dots button -->
                    <button
                      class="w-5.5 h-8 rounded-md border border-gray-300 flex items-center justify-center hover:bg-gray-100"
                      @click.stop="toggleActionMenu(setting.id)"
                    >
                      <icon name="3dots" class="rotate-90" />
                    </button>
                  </div>
                </div>

                <!-- Dropdown actions -->
                <div
                  v-if="openActionMenuId === setting.id"
                  @mouseleave="openActionMenuId = null"
                  @click.stop
                  :class="[
                    'absolute right-0 z-[99999] w-40 bg-white border border-gray-200 rounded-lg shadow-xl p-2 space-y-0.5',
                    paginatedData.length === 1
                      ? 'bottom-0 top-auto'
                      : 'top-12 bottom-auto',
                  ]"
                >
                  <!-- Update -->
                  <button
                    type="button"
                    class="w-full flex gap-2 items-center text-left px-2 py-2 hover:bg-green-50 rounded-md text-xs"
                    @click="handleAction('update', setting)"
                  >
                    <icon
                      name="edit"
                      class="rounded-lg bg-defaultGreen text-white p-1"
                    />
                    Update
                  </button>

                  <!-- Delete -->
                  <button
                    type="button"
                    class="w-full flex gap-2 items-center text-left px-2 py-2 hover:bg-red-50 rounded-md text-xs"
                    @click="handleAction('delete', setting)"
                  >
                    <icon
                      name="delete"
                      class="rounded-lg bg-red-500 text-white p-1"
                    />
                    Delete
                  </button>
                </div>
              </td>
            </tr>

            <!-- Empty State -->
            <tr v-if="!loading && paginatedData.length === 0">
              <td colspan="5" class="py-12 text-center">
                <div class="flex flex-col items-center gap-2 text-slate-400">
                  <icon name="settings" class="text-3xl" />

                  <p class="font-semibold text-slate-600">
                    No generation settings found
                  </p>

                  <p class="text-xs">
                    Add a configuration or try another search.
                  </p>
                </div>
              </td>
            </tr>

            <!-- Loading -->
            <tr v-if="loading">
              <td colspan="5" class="py-10 text-center text-slate-400">
                Loading generation settings...
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div class="flex flex-wrap justify-between items-center gap-3 mt-4">
        <div class="text-gray-700 text-sm">
          Showing {{ startIndex }} to {{ endIndex }} of
          {{ filteredData.length }} entries
        </div>

        <div class="flex items-center gap-1 text-sm">
          <button
            type="button"
            @click="changePage(currentPage - 1)"
            :disabled="currentPage === 1"
            class="px-3 py-1 bg-gray-300 text-gray-700 rounded-l-md hover:bg-gray-400 disabled:opacity-40"
          >
            &lt;
          </button>

          <button
            v-for="page in pageNumbers"
            :key="'page-' + page"
            type="button"
            @click="changePage(page)"
            :class="{
              'bg-defaultGreen text-white': currentPage === page,
              'bg-gray-200 text-gray-700': currentPage !== page,
            }"
            class="px-3 py-1 rounded-md hover:bg-green-300"
          >
            {{ page }}
          </button>

          <button
            type="button"
            @click="changePage(currentPage + 1)"
            :disabled="currentPage === totalPages"
            class="px-3 py-1 bg-gray-300 text-gray-700 rounded-r-md hover:bg-gray-400 disabled:opacity-40"
          >
            &gt;
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- Add / Edit Modal -->
  <GenerationSettingModal
    :model-value="showSettingsModal"
    :selected-setting="selectedSetting"
    @update:model-value="showSettingsModal = $event"
    @saved="handleSettingsSaved"
  />

  <!-- See Details Modal -->

  <!-- See Details Modal -->

  <!-- See Details Modal -->
  <div
    v-if="showRulesModal && selectedSetting"
    class="fixed inset-0 z-[100] flex items-center justify-center bg-slate-950/50 p-4 backdrop-blur-sm"
    @click.self="closeRulesModal"
  >
    <div
      class="flex max-h-[90vh] w-full max-w-3xl flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-2xl"
    >
      <!-- Header -->
      <!-- <div
        class="flex items-center justify-between border-b border-slate-200 px-6 py-4"
      >
        <div class="flex items-center gap-3">
          <div
            class="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-50 text-emerald-700"
          >
            <icon name="settings" />
          </div>

          <div>
            <h3 class="text-base font-bold text-slate-800">
              Generation Settings
            </h3>
            <p class="mt-0.5 text-xs text-slate-500">
              {{ selectedSetting.school_year }} ·
              {{ getSemesterLabel(selectedSetting.semester) }}
            </p>
          </div>
        </div>

        <div class="flex items-center gap-3">
          <span
            :class="
              selectedSetting.is_active
                ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                : 'bg-slate-100 text-slate-500 border-slate-200'
            "
            class="rounded-md border px-2.5 py-1 text-xs font-semibold"
          >
            {{ selectedSetting.is_active ? "Active" : "Inactive" }}
          </span>

          <button
            type="button"
            @click="closeRulesModal"
            class="flex h-8 w-8 items-center justify-center rounded-lg text-slate-400 transition hover:bg-slate-100 hover:text-slate-700"
          >
            <icon name="x" />
          </button>
        </div>
      </div> -->

      <div class="modal-header">
        <div class="flex items-center gap-3">
          <!-- Icon -->
          <div class="glass-container">
            <icon name="book-open" class="text-white" />
          </div>

          <!-- Title -->
          <div>
            <h2 class="text-lg font-semibold text-white">
              Generation Settings
            </h2>

            <p class="text-xs text-green-100">
              {{ selectedSetting.school_year }} ·
              {{ getSemesterLabel(selectedSetting.semester) }}
            </p>
          </div>
        </div>

        <icon
          :name="'circle-close3'"
          @click="closeRulesModal"
          class="close-button-header"
        />
      </div>

      <!-- Modal Body -->
      <div class="flex-1 space-y-5 overflow-y-auto p-6">
        <!-- BASIC INFORMATION -->
        <section>
          <div class="mb-3 flex items-center justify-between">
            <h4 class="text-sm font-semibold text-slate-800">
              Basic Information
            </h4>
            <span
              class="text-[10px] font-medium uppercase tracking-wider text-slate-400"
            >
              Configuration Overview
            </span>
          </div>

          <div class="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div class="rounded-lg border border-slate-200 bg-slate-50 p-3">
              <p class="text-[11px] font-medium text-slate-400">School Year</p>
              <p class="mt-1 text-sm font-bold text-slate-700">
                {{ selectedSetting.school_year }}
              </p>
            </div>

            <div class="rounded-lg border border-slate-200 bg-slate-50 p-3">
              <p class="text-[11px] font-medium text-slate-400">Semester</p>
              <p class="mt-1 text-sm font-bold text-slate-700">
                {{ getSemesterLabel(selectedSetting.semester) }}
              </p>
            </div>

            <div class="rounded-lg border border-slate-200 bg-slate-50 p-3">
              <p class="text-[11px] font-medium text-slate-400">Start Time</p>
              <p class="mt-1 text-sm font-bold text-slate-700">
                {{ formatHour(selectedSetting.start_hour) }}
              </p>
            </div>

            <div class="rounded-lg border border-slate-200 bg-slate-50 p-3">
              <p class="text-[11px] font-medium text-slate-400">End Time</p>
              <p class="mt-1 text-sm font-bold text-slate-700">
                {{ formatHour(selectedSetting.end_hour) }}
              </p>
            </div>
          </div>
        </section>

        <!-- LEARNING MODE -->

        <section>
          <div class="mb-3">
            <h4 class="text-sm font-semibold text-slate-800">
              Learning Mode Allocation
            </h4>
            <p class="text-[11px] text-slate-400">
              Target distribution of class delivery modes.
            </p>
          </div>

          <div class="rounded-lg border border-slate-200 bg-white p-4">
            <div
              class="flex h-1.5 w-full overflow-hidden rounded-full bg-slate-100"
            >
              <!-- Face-to-Face -->
              <div
                class="h-full bg-emerald-500 transition-all duration-300"
                :style="{
                  width: `${Math.min(
                    100,
                    Math.max(
                      0,
                      Number(
                        selectedSetting.target_face_to_face_percentage || 0,
                      ) * 100,
                    ),
                  )}%`,
                }"
              ></div>

              <!-- Online -->
              <div
                class="h-full bg-blue-500 transition-all duration-300"
                :style="{
                  width: `${Math.min(
                    100,
                    Math.max(
                      0,
                      Number(selectedSetting.online_percentage || 0) * 100,
                    ),
                  )}%`,
                }"
              ></div>
            </div>

            <!-- Legend -->
            <div class="mt-4 flex flex-wrap items-center justify-between gap-3">
              <div class="flex items-center gap-2">
                <span class="h-2.5 w-2.5 rounded-full bg-emerald-500"></span>
                <span class="text-xs font-medium text-slate-600">
                  Face-to-Face
                </span>
                <span class="text-sm font-bold text-emerald-700">
                  {{
                    (
                      Number(
                        selectedSetting.target_face_to_face_percentage || 0,
                      ) * 100
                    ).toFixed(0)
                  }}%
                </span>
              </div>

              <div class="flex items-center gap-2">
                <span class="h-2.5 w-2.5 rounded-full bg-blue-500"></span>
                <span class="text-xs font-medium text-slate-600"> Online </span>
                <span class="text-sm font-bold text-blue-700">
                  {{
                    (
                      Number(selectedSetting.online_percentage || 0) * 100
                    ).toFixed(0)
                  }}%
                </span>
              </div>
            </div>
          </div>
        </section>

        <!-- ALLOWED DAYS -->

        <section class="space-y-4">
          <!-- HEADER -->
          <div class="flex items-center justify-between">
            <div>
              <h4 class="text-sm font-semibold text-slate-800">
                Allowed Scheduling Days
              </h4>
              <p class="text-[11px] text-slate-400">Configured availability</p>
            </div>

            <span
              class="rounded-full bg-green-50 px-2.5 py-1 text-[11px] font-semibold text-green-700"
            >
              {{ selectedSetting.allowed_days?.length || 0 }} of 7 days
            </span>
          </div>

          <!-- DAY PREVIEW -->
          <div class="grid grid-cols-3 gap-2">
            <div
              v-for="day in selectedSetting.allowed_days || []"
              :key="day"
              class="relative flex items-center gap-2.5 overflow-hidden rounded-xl border border-green-200 p-3 shadow-sm"
            >
              <!-- DAY INDICATOR -->
              <div
                class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-green-600 text-xs font-bold text-white shadow-sm shadow-green-200"
              >
                {{ day.substring(0, 2).toUpperCase() }}
              </div>

              <!-- DAY NAME -->
              <span class="truncate text-xs font-semibold text-green-800">
                {{ day }}
              </span>

              <!-- CHECK INDICATOR -->
              <div
                class="ml-auto flex h-[18px] w-[18px] shrink-0 items-center justify-center rounded-md border border-green-600 bg-green-600 text-white"
              >
                <icon name="check" size="xs" />
              </div>

              <!-- BOTTOM ACCENT -->
              <!-- <div
                class="absolute bottom-0 left-3 right-3 h-[2px] rounded-full bg-green-500"
              /> -->
            </div>
          </div>

          <!-- EMPTY STATE -->
          <div
            v-if="!selectedSetting.allowed_days?.length"
            class="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50 px-4 py-7 text-center"
          >
            <div
              class="mb-2 flex h-10 w-10 items-center justify-center rounded-full bg-slate-100 text-slate-400"
            >
              <icon name="calendar-x" size="lg" />
            </div>

            <p class="text-xs font-semibold text-slate-600">
              No scheduling days configured
            </p>

            <p class="mt-1 text-[11px] text-slate-400">
              No available days have been selected for this setting.
            </p>
          </div>

          <!-- FOOTER -->
          <div
            class="flex items-start gap-2 rounded-lg bg-slate-50 px-3 py-2.5"
          >
            <icon name="info" class="mt-0.5 shrink-0 text-slate-400" />

            <p class="text-[11px] leading-relaxed text-slate-500">
              These are the days permitted by the scheduling configuration. The
              generation algorithm uses these days when creating faculty
              schedules.
            </p>
          </div>
        </section>

        <!-- INSTITUTIONAL BRANCHES -->

        <section class="space-y-4">
          <!-- SECTION HEADER -->
          <div class="flex items-center justify-between">
            <div class="flex items-start gap-3">
              <div>
                <h4 class="text-sm font-bold text-slate-800">
                  Institutional Branches
                </h4>
                <p class="mt-0.5 text-[11px] text-slate-400">
                  Participating institutions in schedule generation
                </p>
              </div>
            </div>

            <div class="text-right">
              <p class="text-lg font-bold leading-none text-slate-800">
                {{ getEnabledBranchesCount(selectedSetting) }}
                <span class="text-xs font-medium text-slate-400">/ 4</span>
              </p>
              <p
                class="mt-1 text-[10px] font-semibold uppercase tracking-wide text-slate-400"
              >
                Active branches
              </p>
            </div>
          </div>

          <!-- BRANCH CARDS -->
          <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
            <div
              v-for="branch in getInstitutionalBranches(selectedSetting)"
              :key="branch.key"
              class="group relative overflow-hidden rounded-xl border p-3.5 transition-all duration-200"
              :class="
                branch.enabled
                  ? 'border-emerald-200 '
                  : 'border-slate-200 bg-white hover:border-slate-300'
              "
            >
              <!-- STATUS ACCENT -->
              <div
                class="absolute left-0 top-0 h-full w-1"
                :class="branch.enabled ? 'bg-emerald-500' : 'bg-slate-200'"
              ></div>

              <div class="flex items-start justify-between gap-2 pl-1">
                <!-- BRANCH INFO -->
                <div class="flex min-w-0 items-center gap-3">
                  <div
                    class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl"
                    :class="
                      branch.enabled
                        ? 'bg-emerald-100 text-emerald-700'
                        : 'bg-slate-100 text-slate-400'
                    "
                  >
                    <icon name="building" size="lg" />
                  </div>

                  <div class="min-w-0">
                    <p class="truncate text-sm font-bold text-slate-800">
                      {{ branch.label }}
                    </p>

                    <p
                      class="mt-1 text-[11px] font-medium"
                      :class="
                        branch.enabled ? 'text-emerald-700' : 'text-slate-400'
                      "
                    >
                      {{
                        branch.enabled
                          ? `Institute ID: ${branch.id}`
                          : "Not configured"
                      }}
                    </p>
                  </div>
                </div>

                <!-- STATUS -->
                <span
                  class="inline-flex shrink-0 items-center gap-1.5 rounded-full px-2 py-1 text-[10px] font-bold"
                  :class="
                    branch.enabled
                      ? 'bg-emerald-100 text-emerald-700'
                      : 'bg-slate-100 text-slate-500'
                  "
                >
                  <span
                    class="h-1.5 w-1.5 rounded-full"
                    :class="branch.enabled ? 'bg-emerald-500' : 'bg-slate-400'"
                  ></span>
                  {{ branch.enabled ? "Enabled" : "Disabled" }}
                </span>
              </div>

              <!-- BOTTOM INFO -->
              <div
                class="mt-3 flex items-center justify-between border-t pt-2.5 pl-1"
                :class="
                  branch.enabled ? 'border-emerald-100' : 'border-slate-100'
                "
              >
                <span class="text-[10px] font-medium text-slate-400">
                  {{
                    branch.enabled
                      ? "Included in generation"
                      : "Excluded from generation"
                  }}
                </span>

                <icon
                  :name="branch.enabled ? 'check-circle-2' : 'minus-circle'"
                  size="sm"
                  :class="
                    branch.enabled ? 'text-emerald-500' : 'text-slate-300'
                  "
                />
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- Sticky Footer -->
      <div
        class="flex items-center justify-between border-t border-slate-200 bg-slate-50 px-6 py-3"
      >
        <p class="text-[11px] text-slate-400">
          Generation Settings · ID #{{ selectedSetting.id }}
        </p>
        <button type="button" class="btn-cancel" @click="closeRulesModal">
          Cancel
        </button>
      </div>
    </div>
  </div>

  <!-- Delete Confirmation -->
  <div v-if="showDeleteModal" class="delete-container">
    <div class="delete-box">
      <div class="delete-icon">
        <icon name="question" class="text-red-600" />
      </div>

      <h1 class="delete-title">Delete Confirmation</h1>

      <p class="delete-text">
        Are you sure you want to delete
        <b>
          {{ recordToDelete?.school_year }} -
          {{ getSemesterLabel(recordToDelete?.semester) }}
        </b>
        ? This action cannot be undone.
      </p>

      <div class="delete-actions">
        <button
          type="button"
          class="btn-cancel"
          @click="showDeleteModal = false"
        >
          No, Cancel
        </button>

        <button
          type="button"
          class="btn-cancel-confirm"
          :disabled="deleting"
          @click="confirmDelete"
        >
          {{ deleting ? "Deleting..." : "Yes, Delete" }}
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import icon from "@/assets/icon.vue";
import { toast } from "vue3-toastify";
import axios from "axios";
import GenerationSettingModal from "../modals/add-generation-settings.vue";

export default {
  name: "TableGenerationSettings",

  components: {
    icon,
    GenerationSettingModal,
  },

  data() {
    return {
      currentPage: 1,
      itemsPerPage: 10,
      searchQuery: "",

      isTable: true,
      loading: false,
      deleting: false,

      showSettingsModal: false,
      showDeleteModal: false,
      showRulesModal: false,

      selectedSetting: null,
      recordToDelete: null,

      generationSettings: [],

      // Action dropdown
      openActionMenuId: null,
    };
  },

  computed: {
    filteredData() {
      let result = this.generationSettings || [];

      if (this.searchQuery.trim()) {
        const query = this.searchQuery.toLowerCase().trim();

        result = result.filter((setting) => {
          return (
            setting.school_year?.toLowerCase().includes(query) ||
            this.getSemesterLabel(setting.semester)
              .toLowerCase()
              .includes(query) ||
            setting.generation_strategy?.toLowerCase().includes(query) ||
            String(setting.id).includes(query)
          );
        });
      }

      return result;
    },

    paginatedData() {
      const start = (this.currentPage - 1) * this.itemsPerPage;

      return this.filteredData.slice(start, start + this.itemsPerPage);
    },

    totalPages() {
      return Math.ceil(this.filteredData.length / this.itemsPerPage) || 1;
    },

    pageNumbers() {
      const total = this.totalPages;

      if (total <= 3) {
        return Array.from({ length: total }, (_, i) => i + 1);
      }

      let start = this.currentPage - 1;
      let end = this.currentPage + 1;

      if (start < 1) {
        start = 1;
        end = 3;
      }

      if (end > total) {
        end = total;
        start = total - 2;
      }

      return Array.from({ length: end - start + 1 }, (_, i) => start + i);
    },

    startIndex() {
      return this.filteredData.length === 0
        ? 0
        : (this.currentPage - 1) * this.itemsPerPage + 1;
    },

    endIndex() {
      return Math.min(
        this.currentPage * this.itemsPerPage,
        this.filteredData.length,
      );
    },
  },

  methods: {
    // =========================================
    // ACTION DROPDOWN
    // =========================================

    toggleActionMenu(id) {
      this.openActionMenuId = this.openActionMenuId === id ? null : id;
    },

    handleAction(action, setting) {
      this.openActionMenuId = null;

      if (action === "update") {
        this.toggleEdit(setting);
      }

      if (action === "delete") {
        this.toggleDelete(setting);
      }
    },

    // =========================================
    // SEE DETAILS
    // =========================================

    viewRules(setting) {
      if (!setting) return;

      this.openActionMenuId = null;
      this.selectedSetting = setting;
      this.showRulesModal = true;
    },

    closeRulesModal() {
      this.showRulesModal = false;
      this.selectedSetting = null;
    },

    // =========================================
    // INSTITUTIONAL BRANCHES
    // =========================================

    getEnabledBranchesCount(setting) {
      return [
        setting.main_branch_id,
        setting.samal_branch_id,
        setting.dapecol_branch_id,
        setting.iaas_institute_id,
      ].filter((id) => id !== null && id !== undefined).length;
    },

    getInstitutionalBranches(setting) {
      return [
        {
          key: "main_branch_id",
          label: "Main Branch",
          id: setting.main_branch_id,
          enabled: setting.main_branch_id != null,
        },
        {
          key: "samal_branch_id",
          label: "Samal Branch",
          id: setting.samal_branch_id,
          enabled: setting.samal_branch_id != null,
        },
        {
          key: "dapecol_branch_id",
          label: "Dapecol Branch",
          id: setting.dapecol_branch_id,
          enabled: setting.dapecol_branch_id != null,
        },
        {
          key: "iaas_institute_id",
          label: "IAAS Institute",
          id: setting.iaas_institute_id,
          enabled: setting.iaas_institute_id != null,
        },
      ];
    },

    // =========================================
    // LOAD GENERATION SETTINGS
    // =========================================

    async loadGenerationSettings() {
      this.loading = true;

      try {
        const response = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/generation-settings",
        );

        this.generationSettings = Array.isArray(response.data)
          ? response.data
          : [];

        if (this.currentPage > this.totalPages) {
          this.currentPage = this.totalPages;
        }
      } catch (error) {
        console.error("Failed to load generation settings:", error);
        toast.error("Failed to load generation settings.");
      } finally {
        this.loading = false;
      }
    },

    // =========================================
    // ADD / EDIT
    // =========================================

    toggleAdd() {
      this.openActionMenuId = null;
      this.selectedSetting = null;
      this.showSettingsModal = true;
    },

    toggleEdit(setting) {
      this.selectedSetting = { ...setting };
      this.showSettingsModal = true;
    },

    closeSettingsModal() {
      this.showSettingsModal = false;
      this.selectedSetting = null;
    },

    async handleSettingsSaved() {
      await this.loadGenerationSettings();
      this.selectedSetting = null;
      this.showSettingsModal = false;
    },

    // =========================================
    // DELETE
    // =========================================

    toggleDelete(setting) {
      this.recordToDelete = setting;
      this.showDeleteModal = true;
    },

    async confirmDelete() {
      if (!this.recordToDelete?.id) {
        toast.error("Invalid generation settings ID.");
        return;
      }

      this.deleting = true;

      try {
        await axios.delete(
          `${process.env.VUE_APP_API_BASE_URL}/generation-settings/${this.recordToDelete.id}`,
        );

        this.showDeleteModal = false;
        this.recordToDelete = null;

        await this.loadGenerationSettings();

        toast.success("Generation settings deleted successfully.");
      } catch (error) {
        console.error("Delete failed:", error);

        toast.error(
          error.response?.data?.message ||
            "Failed to delete generation settings.",
        );
      } finally {
        this.deleting = false;
      }
    },

    // =========================================
    // PAGINATION
    // =========================================

    changePage(page) {
      this.openActionMenuId = null;
      this.currentPage = Math.max(1, Math.min(page, this.totalPages));
    },

    // =========================================
    // FORMATTING
    // =========================================

    getSemesterLabel(semester) {
      const labels = {
        1: "1st Semester",
        2: "2nd Semester",
        3: "Summer",
      };

      return labels[semester] || "Unknown Semester";
    },

    formatHour(hour) {
      if (hour === null || hour === undefined) return "--";

      const value = Number(hour);
      const suffix = value >= 12 ? "PM" : "AM";
      const formattedHour = value % 12 || 12;

      return `${formattedHour}:00 ${suffix}`;
    },

    getSpecialRules(setting) {
      return [
        {
          key: "samal_full_day_f2f",
          label: "Samal Full-Day F2F",
          description: "Full-day face-to-face scheduling for Samal.",
          enabled: !!setting.samal_full_day_f2f,
        },
        {
          key: "dapecol_full_day_f2f",
          label: "Dapecol Full-Day F2F",
          description: "Whole-day face-to-face scheduling for Dapecol.",
          enabled: !!setting.dapecol_full_day_f2f,
        },
        {
          key: "dapecol_no_online",
          label: "Dapecol No Online Classes",
          description: "Disables online classes for Dapecol.",
          enabled: !!setting.dapecol_no_online,
        },
        {
          key: "iaas_interchangeable_rooms",
          label: "IAAS Interchangeable Rooms",
          description: "Allows interchangeable lecture and laboratory rooms.",
          enabled: !!setting.iaas_interchangeable_rooms,
        },
      ];
    },

    getEnabledRulesCount(setting) {
      return this.getSpecialRules(setting).filter((rule) => rule.enabled)
        .length;
    },
  },

  async mounted() {
    await this.loadGenerationSettings();
  },
};
</script>
