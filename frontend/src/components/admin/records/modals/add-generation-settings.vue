<template>
  <div
    v-if="modelValue"
    class="modal-overlay"
    @click.self="!loading && closeModal()"
  >
    <div class="modal-wrapper">
      <form @submit.prevent="saveSettings" class="modal-container">
        <!-- HEADER -->
        <div class="modal-header">
          <div class="flex items-center gap-3">
            <div class="glass-container">
              <icon name="circle-add2" class="text-white" />
            </div>

            <div>
              <h2 class="text-lg font-semibold text-white">
                {{
                  isEditMode
                    ? "Edit Generation Settings"
                    : "Add Generation Settings"
                }}
              </h2>
              <p class="text-xs text-green-100">
                Configure scheduling rules, faculty workload, and institutional
                settings.
              </p>
            </div>
          </div>

          <icon
            name="circle-close3"
            @click="!loading && closeModal()"
            class="close-button-header"
          />
        </div>

        <!-- BODY -->
        <div
          class="w-[65vw] min-w-[540px] max-w-[900px] modal-body h-[75vh] overflow-y-auto space-y-6"
        >
          <!-- ERROR -->
          <div
            v-if="errorMessage"
            class="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700"
          >
            <icon name="alert-circle" class="mt-0.5 shrink-0" />
            <span>{{ errorMessage }}</span>
          </div>

          <!-- 1. ACADEMIC PERIOD -->
          <section class="space-y-3">
            <div class="flex items-center gap-2">
              <icon name="calendar" class="text-green-700" />
              <h3 class="text-sm font-semibold text-gray-800">
                Academic Period
              </h3>
            </div>

            <div class="grid grid-cols-2 gap-3">
              <div class="space-y-2">
                <label class="input-label">School Year</label>

                <select
                  v-model="form.school_year_id"
                  @change="handleSchoolYearChange"
                  required
                  class="input-text w-full"
                  :disabled="loading"
                >
                  <option disabled value="">Select School Year</option>

                  <option
                    v-for="year in availableSchoolYears"
                    :key="year.school_year_name"
                    :value="year.school_year_name"
                  >
                    {{ year.school_year_name }}
                  </option>
                </select>
              </div>

              <div class="space-y-2">
                <label class="input-label">Semester</label>

                <select
                  v-model.number="form.semester"
                  required
                  class="input-text w-full"
                  :disabled="loading || !availableSemesters.length"
                >
                  <option disabled :value="null">Select Semester</option>

                  <option
                    v-for="semester in availableSemesters"
                    :key="semester.school_year_id"
                    :value="Number(semester.semester)"
                  >
                    {{ getSemesterLabel(semester.semester) }}
                  </option>
                </select>
              </div>
            </div>

            <!-- <div
              v-if="selectedSchoolYear"
              class="flex items-center gap-2 rounded-lg border border-green-100 bg-green-50 px-3 py-2"
            >
              <icon name="check-circle" class="text-green-700" />
              <p class="text-xs text-green-800">
                Selected academic period:
                <strong>{{ selectedSchoolYear.school_year_name }}</strong>
                -
                <strong>
                  {{ getSemesterLabel(selectedSchoolYear.semester) }}
                </strong>
              </p>
            </div> -->
          </section>

          <!-- 2. SCHEDULING TIME -->
          <section class="space-y-3">
            <div class="flex items-center gap-2">
              <icon name="time" class="text-green-700" />
              <h3 class="text-sm font-semibold text-gray-800">
                Scheduling Time Configuration
              </h3>
            </div>

            <div class="grid grid-cols-2 gap-3">
              <div class="space-y-2">
                <label class="input-label">Earliest Start Hour</label>

                <div class="relative">
                  <input
                    v-model.number="form.start_hour"
                    type="number"
                    min="0"
                    max="23"
                    required
                    class="input-text w-full pr-14"
                    :disabled="loading"
                  />

                  <span
                    class="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-400"
                  >
                    Hour
                  </span>
                </div>
              </div>

              <div class="space-y-2">
                <label class="input-label">Latest End Hour</label>

                <div class="relative">
                  <input
                    v-model.number="form.end_hour"
                    type="number"
                    min="1"
                    max="24"
                    required
                    class="input-text w-full pr-14"
                    :disabled="loading"
                  />

                  <span
                    class="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-400"
                  >
                    Hour
                  </span>
                </div>
              </div>
            </div>

            <div
              class="rounded-lg border border-blue-100 bg-blue-50 p-3 flex items-start gap-2"
            >
              <icon name="info" class="text-blue-600 mt-0.5" />
              <p class="text-xs text-blue-800">
                The scheduling algorithm will only generate classes within the
                configured time range.
              </p>
            </div>
          </section>

          <!-- 3. ALLOWED DAYS -->

          <section class="space-y-4">
            <!-- HEADER -->
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-2.5">
                <!-- <div
                  class="flex h-8 w-8 items-center justify-center rounded-lg bg-green-50 text-green-700"
                >
                  <icon name="calendar" />
                </div> -->
                <icon name="calendar" class="text-green-700" />
                <div>
                  <h3 class="text-sm font-semibold text-gray-800">
                    Allowed Scheduling Days
                  </h3>
                  <!-- <p class="text-[11px] text-gray-400">
                    Choose available scheduling days
                  </p> -->
                </div>
              </div>

              <button
                type="button"
                :disabled="loading"
                @click="
                  form.allowed_days =
                    (form.allowed_days || []).length === days.length
                      ? []
                      : [...days]
                "
                class="rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-xs font-semibold text-gray-600 shadow-sm transition-all hover:border-green-300 hover:bg-green-50 hover:text-green-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {{
                  (form.allowed_days || []).length === days.length
                    ? "Clear All"
                    : "Select All"
                }}
              </button>
            </div>

            <!-- SELECTED DAYS COUNTER -->
            <div class="flex items-center justify-between">
              <span class="text-xs text-gray-500">
                Scheduling availability
              </span>

              <span
                class="rounded-full bg-green-50 px-2.5 py-1 text-[11px] font-semibold text-green-700"
              >
                {{ (form.allowed_days || []).length }} of
                {{ days.length }} selected
              </span>
            </div>

            <!-- DAY SELECTION -->
            <div class="grid grid-cols-2 gap-2 sm:grid-cols-4">
              <label
                v-for="day in days"
                :key="day"
                class="group relative flex cursor-pointer select-none items-center justify-between rounded-xl border p-3 transition-all duration-200"
                :class="[
                  (form.allowed_days || []).includes(day)
                    ? 'border-green-400 bg-gradient-to-br from-green-50 to-emerald-50 shadow-sm shadow-green-100/70'
                    : 'border-gray-200 bg-white hover:border-green-200 hover:bg-gray-50',
                  loading ? 'pointer-events-none opacity-60' : '',
                ]"
              >
                <input
                  v-model="form.allowed_days"
                  type="checkbox"
                  :value="day"
                  :disabled="loading"
                  class="sr-only"
                />

                <div class="flex min-w-0 items-center gap-2.5">
                  <!-- DAY INDICATOR -->
                  <div
                    class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-xs font-bold transition-all duration-200"
                    :class="
                      (form.allowed_days || []).includes(day)
                        ? 'bg-green-600 text-white shadow-sm shadow-green-200'
                        : 'bg-gray-100 text-gray-500 group-hover:bg-green-50 group-hover:text-green-700'
                    "
                  >
                    {{ day.substring(0, 2).toUpperCase() }}
                  </div>

                  <!-- DAY NAME -->
                  <span
                    class="truncate text-xs font-semibold transition-colors"
                    :class="
                      (form.allowed_days || []).includes(day)
                        ? 'text-green-800'
                        : 'text-gray-600 group-hover:text-gray-800'
                    "
                  >
                    {{ day }}
                  </span>
                </div>

                <!-- CUSTOM CHECK INDICATOR -->
                <div
                  class="flex h-[18px] w-[18px] shrink-0 items-center justify-center rounded-md border transition-all duration-200"
                  :class="
                    (form.allowed_days || []).includes(day)
                      ? 'border-green-600 bg-green-600 text-white'
                      : 'border-gray-300 bg-white group-hover:border-green-400'
                  "
                >
                  <icon
                    v-if="(form.allowed_days || []).includes(day)"
                    name="check"
                    class="text-white"
                    size="xs"
                  />
                </div>

                <!-- SELECTED ACCENT -->
                <!-- <div
                  v-if="(form.allowed_days || []).includes(day)"
                  class="absolute bottom-0 left-3 right-3 h-[2px] rounded-full bg-green-500"
                /> -->
              </label>
            </div>

            <!-- FOOTER -->
            <div
              class="flex items-start gap-2 rounded-lg bg-gray-50 px-3 py-2.5"
            >
              <icon name="info" class="mt-0.5 shrink-0 text-gray-400" />

              <p class="text-[11px] leading-relaxed text-gray-500">
                Selected days will be considered by the scheduling algorithm
                when generating faculty schedules. Unselected days will be
                excluded.
              </p>
            </div>
          </section>

          <!-- 7. SCHEDULING DISTRIBUTION -->
          <section class="space-y-4">
            <div class="flex items-center gap-2">
              <icon name="graph1" class="text-green-700" />
              <h3 class="text-sm font-semibold text-gray-800">
                Scheduling Distribution
              </h3>
            </div>

            <p class="text-xs text-gray-500">
              Set the target proportion of face-to-face and online classes for
              the scheduling algorithm.
            </p>

            <!-- INPUT CARDS -->
            <div class="grid grid-cols-2 gap-3">
              <!-- FACE TO FACE -->
              <div class="rounded-xl border bg-white p-4 space-y-3">
                <div class="flex items-center gap-2">
                  <div
                    class="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-100"
                  >
                    <icon name="users" class="text-emerald-700" />
                  </div>
                  <div>
                    <p class="text-xs font-semibold text-gray-800">
                      Face-to-Face
                    </p>
                    <p class="text-[10px] text-gray-500">On-campus classes</p>
                  </div>
                </div>

                <div class="flex items-center gap-2">
                  <input
                    v-model.number="form.target_face_to_face_percentage"
                    type="number"
                    min="0"
                    max="1"
                    step="0.05"
                    required
                    class="input-text w-full bg-white"
                    :disabled="loading"
                  />
                  <span class="text-sm font-bold text-emerald-700">
                    {{
                      (
                        Number(form.target_face_to_face_percentage || 0) * 100
                      ).toFixed(0)
                    }}%
                  </span>
                </div>
              </div>

              <!-- ONLINE -->
              <div class="rounded-xl border p-4 space-y-3">
                <div class="flex items-center gap-2">
                  <div
                    class="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-100"
                  >
                    <icon name="monitor" class="text-blue-700" />
                  </div>
                  <div>
                    <p class="text-xs font-semibold text-gray-800">Online</p>
                    <p class="text-[10px] text-gray-500">Online classes</p>
                  </div>
                </div>

                <div class="flex items-center gap-2">
                  <input
                    v-model.number="form.online_percentage"
                    type="number"
                    min="0"
                    max="1"
                    step="0.05"
                    required
                    class="input-text w-full bg-white"
                    :disabled="loading"
                  />
                  <span class="text-sm font-bold text-blue-700">
                    {{
                      (Number(form.online_percentage || 0) * 100).toFixed(0)
                    }}%
                  </span>
                </div>
              </div>
            </div>

            <!-- DISTRIBUTION VISUALIZATION -->
            <div
              class="rounded-xl border border-gray-200 bg-white p-4 space-y-4"
            >
              <div class="flex items-center justify-between">
                <div>
                  <h4 class="text-sm font-semibold text-gray-800">
                    Distribution Preview
                  </h4>
                  <p class="text-xs text-gray-500 mt-0.5">
                    Live representation of your scheduling targets
                  </p>
                </div>

                <span
                  class="rounded-full px-2.5 py-1 text-[10px] font-semibold"
                  :class="
                    Math.abs(
                      Number(form.target_face_to_face_percentage || 0) +
                        Number(form.online_percentage || 0) -
                        1,
                    ) < 0.000001
                      ? 'bg-green-100 text-green-700'
                      : 'bg-amber-100 text-amber-700'
                  "
                >
                  {{
                    Math.abs(
                      Number(form.target_face_to_face_percentage || 0) +
                        Number(form.online_percentage || 0) -
                        1,
                    ) < 0.000001
                      ? "Balanced"
                      : "Not Balanced"
                  }}
                </span>
              </div>

              <!-- STACKED BAR -->
              <div class="relative">
                <div
                  class="flex h-1.5 w-full overflow-hidden rounded-lg bg-gray-100"
                >
                  <div
                    class="h-full bg-emerald-500 transition-all duration-500 ease-out"
                    :style="{
                      width: `${Math.min(
                        100,
                        Math.max(
                          0,
                          Number(form.target_face_to_face_percentage || 0) *
                            100,
                        ),
                      )}%`,
                    }"
                  ></div>

                  <div
                    class="h-full bg-blue-500 transition-all duration-500 ease-out"
                    :style="{
                      width: `${Math.min(
                        100,
                        Math.max(0, Number(form.online_percentage || 0) * 100),
                      )}%`,
                    }"
                  ></div>
                </div>

                <div
                  class="mt-2 flex justify-between text-[10px] text-gray-400"
                >
                  <span>0%</span>
                  <span>50%</span>
                  <span>100%</span>
                </div>
              </div>

              <!-- LEGEND -->

              <!-- TOTAL -->
              <div
                class="flex items-center justify-between border-t border-gray-100 pt-3"
              >
                <span class="text-xs font-medium text-gray-500">
                  Total Distribution
                </span>
                <span
                  class="text-sm font-bold"
                  :class="
                    Math.abs(
                      Number(form.target_face_to_face_percentage || 0) +
                        Number(form.online_percentage || 0) -
                        1,
                    ) < 0.000001
                      ? 'text-green-700'
                      : 'text-amber-600'
                  "
                >
                  {{
                    (
                      (Number(form.target_face_to_face_percentage || 0) +
                        Number(form.online_percentage || 0)) *
                      100
                    ).toFixed(0)
                  }}%
                </span>
              </div>

              <p
                v-if="
                  Math.abs(
                    Number(form.target_face_to_face_percentage || 0) +
                      Number(form.online_percentage || 0) -
                      1,
                  ) >= 0.000001
                "
                class="flex items-start gap-2 text-xs text-red-700 px-2 border bg-red-50 p-2 rounded-md"
              >
                The combined distribution should equal 100% before saving.
              </p>
            </div>
          </section>

          <!-- 9. INSTITUTIONAL BRANCH CONFIGURATION -->

          <!-- INSTITUTIONAL BRANCH CONFIGURATION -->
          <section class="space-y-4">
            <div class="flex items-center gap-2">
              <icon name="building" class="text-green-700" />
              <h3 class="text-sm font-semibold text-gray-800">
                Institutional Branch Configuration
              </h3>
            </div>

            <p class="text-xs leading-5 text-gray-500">
              Select the institutional campuses that will be included in
              schedule generation. The scheduling algorithm applies predefined
              policies based on the selected campus.
            </p>

            <div
              class="space-y-4 rounded-xl border border-slate-200 bg-white p-4"
            >
              <!-- HEADER -->
              <div class="flex items-center justify-between gap-3">
                <div class="flex items-start gap-3">
                  <!-- <div
                    class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600"
                  >
                    <icon name="map-pin" />
                  </div> -->
                  <icon name="location" class="text-green-700" />
                  <div>
                    <h4 class="text-sm font-bold text-slate-800">
                      Campus Selection
                    </h4>
                    <p class="mt-0.5 text-[11px] text-slate-400">
                      Select campuses to participate in schedule generation.
                    </p>
                  </div>
                </div>

                <div class="shrink-0 text-right">
                  <p class="text-lg font-bold leading-none text-slate-800">
                    {{ selectedInstitutionalBranches.length }}
                    <span class="text-xs font-medium text-slate-400">
                      / {{ institutionalBranches.length }}
                    </span>
                  </p>
                  <p
                    class="mt-1 text-[10px] font-semibold uppercase tracking-wide text-slate-400"
                  >
                    Selected
                  </p>
                </div>
              </div>

              <!-- LOADING -->
              <div
                v-if="branchLoading"
                class="flex items-center justify-center gap-2 rounded-xl border border-slate-100 bg-slate-50 py-8 text-xs font-medium text-slate-500"
              >
                <span
                  class="h-4 w-4 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent"
                ></span>
                Loading campuses...
              </div>

              <!-- CAMPUS OPTIONS -->
              <div v-else class="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <label
                  v-for="branchName in institutionalBranches"
                  :key="branchName"
                  class="group relative cursor-pointer overflow-hidden rounded-xl border p-3.5 transition-all duration-200"
                  :class="[
                    selectedInstitutionalBranches.includes(branchName)
                      ? 'border-indigo-300 bg-indigo-50/40 shadow-sm'
                      : 'border-slate-200 bg-white hover:border-slate-300 hover:bg-slate-50/50',
                    getInstitutionalBranchId(branchName) === null
                      ? 'cursor-not-allowed opacity-60'
                      : '',
                  ]"
                >
                  <!-- ACTIVE ACCENT -->
                  <div
                    class="absolute left-0 top-0 h-full w-1 transition-colors"
                    :class="
                      selectedInstitutionalBranches.includes(branchName)
                        ? 'bg-indigo-500'
                        : 'bg-transparent'
                    "
                  ></div>

                  <div class="flex items-start gap-3 pl-1">
                    <!-- CAMPUS ICON -->
                    <div
                      class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl transition-colors"
                      :class="
                        selectedInstitutionalBranches.includes(branchName)
                          ? 'bg-indigo-100 text-indigo-700'
                          : 'bg-slate-100 text-slate-400'
                      "
                    >
                      <icon name="building" size="lg" />
                    </div>

                    <div class="min-w-0 flex-1">
                      <div class="flex items-start justify-between gap-2">
                        <div class="min-w-0">
                          <p class="truncate text-sm font-bold text-slate-800">
                            {{
                              branchName === "Main"
                                ? "Main Campus"
                                : branchName + " Branch"
                            }}
                          </p>

                          <p
                            class="mt-1 text-[10px] font-medium text-slate-400"
                          >
                            {{
                              getInstitutionalBranchId(branchName) !== null
                                ? `Campus ID: ${getInstitutionalBranchId(
                                    branchName,
                                  )}`
                                : "Campus ID unavailable"
                            }}
                          </p>
                        </div>

                        <input
                          type="checkbox"
                          :checked="
                            selectedInstitutionalBranches.includes(branchName)
                          "
                          :disabled="
                            loading ||
                            getInstitutionalBranchId(branchName) === null
                          "
                          class="mt-0.5 h-4 w-4 shrink-0 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 disabled:cursor-not-allowed"
                          @change="
                            selectInstitutionalBranch(branchName, $event)
                          "
                        />
                      </div>

                      <!-- SELECTION STATUS -->
                      <div class="mt-3 flex items-center justify-between">
                        <span
                          class="inline-flex items-center gap-1.5 rounded-full px-2 py-1 text-[10px] font-bold"
                          :class="
                            selectedInstitutionalBranches.includes(branchName)
                              ? 'bg-indigo-100 text-indigo-700'
                              : getInstitutionalBranchId(branchName) === null
                              ? 'bg-amber-50 text-amber-700'
                              : 'bg-slate-100 text-slate-500'
                          "
                        >
                          <span
                            class="h-1.5 w-1.5 rounded-full"
                            :class="
                              selectedInstitutionalBranches.includes(branchName)
                                ? 'bg-indigo-500'
                                : getInstitutionalBranchId(branchName) === null
                                ? 'bg-amber-500'
                                : 'bg-slate-400'
                            "
                          ></span>

                          {{
                            selectedInstitutionalBranches.includes(branchName)
                              ? "Selected"
                              : getInstitutionalBranchId(branchName) === null
                              ? "Unavailable"
                              : "Not selected"
                          }}
                        </span>

                        <icon
                          v-if="
                            selectedInstitutionalBranches.includes(branchName)
                          "
                          name="check-circle-2"
                          class="text-indigo-500"
                          size="sm"
                        />
                      </div>
                    </div>
                  </div>
                </label>
              </div>

              <!-- CAMPUS POLICIES -->
              <div class="overflow-hidden rounded-xl border border-slate-200">
                <div
                  class="flex items-center gap-2 border-b border-slate-100 bg-slate-50 px-3.5 py-3"
                >
                  <icon name="shield-check" class="text-slate-600" />
                  <div>
                    <p class="text-xs font-bold text-slate-700">
                      Campus Scheduling Policies
                    </p>
                    <p class="text-[10px] text-slate-400">
                      Predefined rules applied by the scheduling algorithm
                    </p>
                  </div>
                  <span
                    class="ml-auto rounded-md bg-slate-200/70 px-2 py-1 text-[9px] font-bold text-slate-500"
                  >
                    READ ONLY
                  </span>
                </div>

                <div class="divide-y divide-slate-100">
                  <!-- MAIN -->
                  <div class="flex gap-3 p-3">
                    <div
                      class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
                    >
                      <icon name="building-2" size="sm" />
                    </div>
                    <div class="min-w-0">
                      <p class="text-xs font-bold text-slate-700">
                        Main Campus
                      </p>
                      <p
                        class="mt-1 text-[11px] leading-relaxed text-slate-500"
                      >
                        Faculty may teach here and at most one additional
                        non-Main branch across the week.
                      </p>
                    </div>
                  </div>

                  <!-- SAMAL -->
                  <div class="flex gap-3 p-3">
                    <div
                      class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600"
                    >
                      <icon name="map-pin" size="sm" />
                    </div>
                    <div class="min-w-0">
                      <p class="text-xs font-bold text-slate-700">
                        Samal Branch
                      </p>
                      <p
                        class="mt-1 text-[11px] leading-relaxed text-slate-500"
                      >
                        Mandatory face-to-face scheduling with full-day campus
                        assignment. Online Main Campus classes may fill vacant
                        periods.
                      </p>
                    </div>
                  </div>

                  <!-- DAPECOL -->
                  <div class="flex gap-3 p-3">
                    <div
                      class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-amber-50 text-amber-600"
                    >
                      <icon name="calendar-days" size="sm" />
                    </div>
                    <div class="min-w-0">
                      <p class="text-xs font-bold text-slate-700">
                        DAPECOL Branch
                      </p>
                      <p
                        class="mt-1 text-[11px] leading-relaxed text-slate-500"
                      >
                        Compressed two-day scheduling arrangement, with one
                        face-to-face day and one online day.
                      </p>
                    </div>
                  </div>

                  <!-- IAAS -->
                  <div class="flex gap-3 p-3">
                    <div
                      class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-violet-50 text-violet-600"
                    >
                      <icon name="flask-conical" size="sm" />
                    </div>
                    <div class="min-w-0">
                      <p class="text-xs font-bold text-slate-700">
                        IAAS Branch
                      </p>
                      <p
                        class="mt-1 text-[11px] leading-relaxed text-slate-500"
                      >
                        Lecture and laboratory rooms are interchangeable when
                        allocating classrooms for IAAS classes.
                      </p>
                    </div>
                  </div>
                </div>

                <!-- POLICY NOTE -->
                <div
                  class="flex items-start gap-2 border-t border-slate-100 bg-blue-50/50 px-3.5 py-3"
                >
                  <icon
                    name="info"
                    class="mt-0.5 shrink-0 text-blue-600"
                    size="sm"
                  />
                  <p class="text-[11px] leading-relaxed text-slate-600">
                    Far branch restrictions are automatically determined by the
                    scheduling algorithm using configured round-trip travel
                    time. Campus policies are predefined and cannot be modified
                    here.
                  </p>
                </div>
              </div>

              <!-- SELECTION SUMMARY -->
              <div
                class="flex items-start justify-between gap-3 rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-3"
              >
                <div class="flex items-start gap-2">
                  <icon
                    name="layers"
                    class="mt-0.5 shrink-0 text-slate-500"
                    size="sm"
                  />
                  <div>
                    <p class="text-[11px] font-bold text-slate-700">
                      Selected Campuses
                    </p>
                    <p class="mt-1 text-[11px] leading-relaxed text-slate-500">
                      {{
                        selectedInstitutionalBranches.length
                          ? selectedInstitutionalBranches.join(", ")
                          : "No campuses selected"
                      }}
                    </p>
                  </div>
                </div>

                <span
                  class="shrink-0 rounded-lg bg-white px-2.5 py-1 text-[10px] font-bold text-slate-600 shadow-sm ring-1 ring-slate-200"
                >
                  {{ selectedInstitutionalBranches.length }} Active
                </span>
              </div>
            </div>
          </section>

          <!-- 10. CONFIGURATION STATUS -->
          <section class="space-y-3">
            <div class="flex items-center gap-2">
              <icon name="setting" class="text-green-700" />
              <h3 class="text-sm font-semibold text-gray-800">
                Configuration Status
              </h3>
            </div>

            <div
              class="flex items-center justify-between gap-4 rounded-2xl border p-4 transition-colors"
              :class="
                form.is_active
                  ? 'border-emerald-200 bg-gradient-to-r from-emerald-50 to-white'
                  : 'border-slate-200 bg-slate-50'
              "
            >
              <div class="flex min-w-0 items-start gap-3">
                <div
                  class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl"
                  :class="
                    form.is_active
                      ? 'bg-emerald-100 text-emerald-700'
                      : 'bg-slate-200 text-slate-500'
                  "
                >
                  <icon :name="form.is_active ? 'circle-check' : 'setting'" />
                </div>

                <div class="min-w-0">
                  <div class="flex flex-wrap items-center gap-2">
                    <p class="text-sm font-semibold text-gray-800">
                      Generation availability
                    </p>
                    <span
                      class="rounded-full px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide"
                      :class="
                        form.is_active
                          ? 'bg-emerald-100 text-emerald-700'
                          : 'bg-slate-200 text-slate-600'
                      "
                    >
                      {{ form.is_active ? "Active" : "Inactive" }}
                    </span>
                  </div>
                  <p class="mt-1 text-xs leading-relaxed text-gray-500">
                    {{
                      form.is_active
                        ? "This configuration can be selected when generating schedules."
                        : "This configuration will be saved and can be activated later."
                    }}
                  </p>
                </div>
              </div>

              <button
                type="button"
                role="switch"
                :aria-checked="form.is_active"
                :aria-label="
                  form.is_active
                    ? 'Disable configuration'
                    : 'Enable configuration'
                "
                :disabled="loading"
                class="relative inline-flex h-7 w-12 shrink-0 items-center rounded-full transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                :class="form.is_active ? 'bg-emerald-600' : 'bg-slate-300'"
                @click="form.is_active = !form.is_active"
              >
                <span
                  class="inline-block h-5 w-5 rounded-full bg-white shadow-md transition-transform duration-200"
                  :class="form.is_active ? 'translate-x-6' : 'translate-x-1'"
                />
              </button>
            </div>
          </section>

          <!-- SUMMARY -->
          <div class="rounded-xl border border-gray-200 bg-gray-50 p-4">
            <div class="flex items-start gap-3">
              <div
                class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-green-100"
              >
                <icon name="book-open" class="text-green-700" />
              </div>

              <div>
                <p class="text-sm font-semibold text-gray-800">
                  Scheduling Configuration Summary
                </p>

                <p class="mt-1 text-xs leading-5 text-gray-500">
                  Review your academic period, scheduling restrictions,
                  distribution preferences, travel limitations, and
                  institutional branch policies before saving. The configuration
                  will be submitted to your generation-settings API.
                </p>
              </div>
            </div>
          </div>
        </div>
        <!-- FOOTER -->
        <div class="modal-footer p-4">
          <button
            type="button"
            class="btn-cancel"
            :disabled="loading"
            @click="closeModal"
          >
            Cancel
          </button>

          <button
            type="submit"
            class="btn-save inline-flex items-center justify-center gap-2"
            :disabled="loading"
          >
            <span
              v-if="loading"
              class="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent"
            ></span>

            <icon v-else :name="isEditMode ? 'edit' : 'save'" />

            {{
              loading
                ? isEditMode
                  ? "Updating Configuration..."
                  : "Saving Configuration..."
                : isEditMode
                ? "Update Configuration"
                : "Save Configuration"
            }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import axios from "axios";
import { mapStores } from "pinia";
import { useFetchDataStore } from "@/store/fetch-data-store";
import icon from "@/assets/icon.vue";
export default {
  name: "AddGenerationSettingModal",
  components: {
    icon,
  },
  props: {
    modelValue: {
      type: Boolean,
      default: false,
    },
    selectedSetting: {
      type: Object,
      default: null,
    },
  },

  emits: ["update:modelValue", "saved"],

  data() {
    return {
      loading: false,
      branchLoading: false,
      errorMessage: "",
      successMessage: "",
      collegeBranches: [],
      days: [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
      ],
      form: this.defaultForm(),
    };
  },

  computed: {
    ...mapStores(useFetchDataStore),

    schoolYears() {
      return Array.isArray(this.fetchDataStore.school_years)
        ? this.fetchDataStore.school_years
        : [];
    },

    institutes() {
      return Array.isArray(this.fetchDataStore.institutes)
        ? this.fetchDataStore.institutes
        : [];
    },

    availableSchoolYears() {
      const uniqueYears = new Map();

      this.schoolYears.forEach((item) => {
        if (item?.school_year_name && !uniqueYears.has(item.school_year_name)) {
          uniqueYears.set(item.school_year_name, item);
        }
      });

      return Array.from(uniqueYears.values());
    },

    availableSemesters() {
      if (!this.form.school_year_id) return [];

      return this.schoolYears
        .filter((item) => item.school_year_name === this.form.school_year_id)
        .sort((a, b) => Number(a.semester) - Number(b.semester));
    },

    selectedSchoolYear() {
      return (
        this.schoolYears.find(
          (item) =>
            item.school_year_name === this.form.school_year_id &&
            Number(item.semester) === Number(this.form.semester),
        ) || null
      );
    },

    institutionalBranches() {
      return ["Main", "Samal", "DAPECOL", "IAAS"];
    },

    selectedInstitutionalBranches() {
      const selected = [];

      if (
        this.form.main_branch_id !== null &&
        this.form.main_branch_id !== ""
      ) {
        selected.push("Main");
      }
      if (
        this.form.samal_branch_id !== null &&
        this.form.samal_branch_id !== ""
      ) {
        selected.push("Samal");
      }
      if (
        this.form.dapecol_branch_id !== null &&
        this.form.dapecol_branch_id !== ""
      ) {
        selected.push("DAPECOL");
      }
      if (
        this.form.iaas_institute_id !== null &&
        this.form.iaas_institute_id !== ""
      ) {
        selected.push("IAAS");
      }

      return selected;
    },

    isEditMode() {
      return Boolean(
        this.selectedSetting?.id ?? this.selectedSetting?.generation_setting_id,
      );
    },

    isFormValid() {
      return Boolean(
        this.form.school_year_id &&
          this.form.semester &&
          this.form.start_hour !== "" &&
          this.form.end_hour !== "" &&
          Array.isArray(this.form.allowed_days) &&
          this.form.allowed_days.length > 0,
      );
    },
  },

  watch: {
    modelValue(newValue) {
      if (newValue) this.initializeModal();
    },

    selectedSetting: {
      deep: true,
      handler(newValue) {
        if (this.modelValue && newValue) {
          this.populateEditForm(newValue);
        }
      },
    },
  },

  methods: {
    getIaasInstituteId() {
      const institutes = this.fetchDataStore.institutes || [];

      const iaas = institutes.find(
        (institute) =>
          String(institute.institute_code).toUpperCase() === "IAAS",
      );

      return iaas ? Number(iaas.institute_id) : null;
    },
    defaultForm() {
      return {
        school_year_id: "",
        semester: null,
        start_hour: 7,
        end_hour: 21,
        allowed_days: [
          "Monday",
          "Tuesday",
          "Wednesday",
          "Thursday",
          "Friday",
          "Saturday",
        ],
        target_face_to_face_percentage: 1,
        online_percentage: 0,

        main_branch_id: null,
        samal_branch_id: null,
        dapecol_branch_id: null,
        iaas_institute_id: null,
        is_active: true,
      };
    },

    async initializeModal() {
      this.errorMessage = "";
      this.successMessage = "";
      this.loading = true;

      try {
        await Promise.all([
          this.initializeSchoolYears(),
          this.fetchCollegeBranches(),
          this.initializeInstitutes(),
        ]);

        if (this.isEditMode && this.selectedSetting) {
          this.populateEditForm(this.selectedSetting);
        } else {
          this.resetForm();
          this.setDefaultSchoolYear();
          this.form.iaas_institute_id = this.getIAASInstituteId();
        }
      } catch (error) {
        console.error("Failed to initialize generation settings:", error);
        this.errorMessage = "Unable to load the required configuration data.";
      } finally {
        this.loading = false;
      }
    },

    async initializeSchoolYears() {
      if (!this.fetchDataStore.school_years?.length) {
        await this.fetchDataStore.fetchSchoolYears();
      }
      return this.schoolYears;
    },

    async initializeInstitutes() {
      if (!this.fetchDataStore.institutes?.length) {
        await this.fetchDataStore.fetchInstitutes();
      }
      return this.institutes;
    },

    async fetchCollegeBranches() {
      this.branchLoading = true;
      try {
        const { data } = await axios.get(
          `${process.env.VUE_APP_API_BASE_URL}/college-branch/get-college-branch`,
        );
        this.collegeBranches = Array.isArray(data) ? data : [];
      } catch (error) {
        console.error("Failed to fetch college branches:", error);
        this.collegeBranches = [];
      } finally {
        this.branchLoading = false;
      }
    },

    setDefaultSchoolYear() {
      const activeYear = this.schoolYears.find(
        (item) => item.is_active === true || Number(item.is_active) === 1,
      );
      const defaultYear = activeYear || this.schoolYears[0];

      if (!defaultYear) return;

      this.form.school_year_id = defaultYear.school_year_name || "";
      this.form.semester = Number(defaultYear.semester) || null;
    },

    getIAASInstituteId() {
      const institute = this.institutes.find(
        (item) =>
          String(item.institute_code || "")
            .trim()
            .toUpperCase() === "IAAS",
      );
      return institute ? Number(institute.institute_id) : null;
    },

    getInstitutionalBranchId(branchName) {
      const normalized = String(branchName || "")
        .trim()
        .toUpperCase();

      if (normalized === "IAAS") return this.getIAASInstituteId();

      const aliases = {
        MAIN: ["MAIN", "MAIN CAMPUS", "DNSC MAIN CAMPUS"],
        SAMAL: ["SAMAL", "SAMAL BRANCH"],
        DAPECOL: ["DAPECOL", "DAVAO PENAL COLONY", "DAPECOL BRANCH"],
      };
      const acceptedNames = aliases[normalized] || [normalized];

      const branch = this.collegeBranches.find((item) => {
        const name = String(
          item.college_branch_name || item.branch_name || item.name || "",
        )
          .trim()
          .toUpperCase();
        return acceptedNames.includes(name);
      });

      return branch?.college_branch_id != null
        ? Number(branch.college_branch_id)
        : null;
    },

    selectInstitutionalBranch(branchName, event) {
      const fieldByBranch = {
        Main: "main_branch_id",
        Samal: "samal_branch_id",
        DAPECOL: "dapecol_branch_id",
        IAAS: "iaas_institute_id",
      };
      const field = fieldByBranch[branchName];
      if (!field) return;

      if (event?.target?.checked) {
        const id = this.getInstitutionalBranchId(branchName);
        if (id !== null && id !== undefined) this.form[field] = Number(id);
      } else {
        this.form[field] = null;
      }
    },

    handleSchoolYearChange() {
      const firstSemester = this.availableSemesters[0];
      this.form.semester = firstSemester
        ? Number(firstSemester.semester)
        : null;
    },

    handleSemesterChange() {
      // selectedSchoolYear and the summary update reactively from the form values.
    },

    getSemesterLabel(semester) {
      const labels = {
        1: "1st Semester",
        2: "2nd Semester",
        3: "Summer",
      };
      return labels[Number(semester)] || `Semester ${semester}`;
    },

    toggleDay(day) {
      if (!Array.isArray(this.form.allowed_days)) this.form.allowed_days = [];
      const index = this.form.allowed_days.indexOf(day);
      if (index === -1) this.form.allowed_days.push(day);
      else this.form.allowed_days.splice(index, 1);
    },

    resetForm() {
      this.form = this.defaultForm();
      this.errorMessage = "";
      this.successMessage = "";
    },

    populateEditForm(setting) {
      if (!setting) return;

      this.form = {
        ...this.defaultForm(),
        ...setting,
        school_year_id:
          setting.school_year ||
          setting.school_year_name ||
          setting.school_year_id ||
          "",
        semester: Number(setting.semester) || null,
        start_hour: Number(setting.start_hour ?? 7),
        end_hour: Number(setting.end_hour ?? 21),
        allowed_days: Array.isArray(setting.allowed_days)
          ? [...setting.allowed_days]
          : [...this.defaultForm().allowed_days],
        target_face_to_face_percentage: Number(
          setting.target_face_to_face_percentage ?? 1,
        ),
        online_percentage: Number(setting.online_percentage ?? 0),

        main_branch_id: setting.main_branch_id ?? null,
        samal_branch_id: setting.samal_branch_id ?? null,
        dapecol_branch_id: setting.dapecol_branch_id ?? null,
        iaas_institute_id:
          setting.iaas_institute_id ?? this.getIAASInstituteId(),
        is_active:
          setting.is_active === true || Number(setting.is_active) === 1,
      };
    },

    closeModal() {
      this.$emit("update:modelValue", false);
      this.errorMessage = "";
      this.successMessage = "";
    },

    buildPayload() {
      return {
        school_year: this.form.school_year_id,
        semester: Number(this.form.semester),
        start_hour: Number(this.form.start_hour),
        end_hour: Number(this.form.end_hour),
        allowed_days: Array.isArray(this.form.allowed_days)
          ? [...this.form.allowed_days]
          : [],
        target_face_to_face_percentage: Number(
          this.form.target_face_to_face_percentage,
        ),
        online_percentage: Number(this.form.online_percentage),

        main_branch_id: this.form.main_branch_id
          ? Number(this.form.main_branch_id)
          : null,
        samal_branch_id: this.form.samal_branch_id
          ? Number(this.form.samal_branch_id)
          : null,
        dapecol_branch_id: this.form.dapecol_branch_id
          ? Number(this.form.dapecol_branch_id)
          : null,
        iaas_institute_id: this.form.iaas_institute_id
          ? Number(this.form.iaas_institute_id)
          : null,
        is_active: Boolean(this.form.is_active),
      };
    },

    async saveSettings() {
      this.errorMessage = "";
      this.successMessage = "";

      if (!this.form.school_year_id) {
        this.errorMessage = "Please select a school year.";
        return;
      }
      if (!this.form.semester) {
        this.errorMessage = "Please select a semester.";
        return;
      }
      if (
        this.form.start_hour === "" ||
        this.form.end_hour === "" ||
        Number(this.form.start_hour) >= Number(this.form.end_hour)
      ) {
        this.errorMessage =
          "The ending hour must be later than the starting hour.";
        return;
      }
      if (
        !Array.isArray(this.form.allowed_days) ||
        this.form.allowed_days.length === 0
      ) {
        this.errorMessage =
          "Please select at least one allowed scheduling day.";
        return;
      }

      const faceToFace = Number(this.form.target_face_to_face_percentage);
      const online = Number(this.form.online_percentage);
      if (
        !Number.isFinite(faceToFace) ||
        !Number.isFinite(online) ||
        faceToFace < 0 ||
        faceToFace > 1 ||
        online < 0 ||
        online > 1
      ) {
        this.errorMessage = "Distribution percentages must be between 0 and 1.";
        return;
      }

      const payload = this.buildPayload();
      const baseUrl = `${process.env.VUE_APP_API_BASE_URL}/generation-settings`;
      const settingId =
        this.selectedSetting?.id ?? this.selectedSetting?.generation_setting_id;

      this.loading = true;
      try {
        let response;
        if (this.isEditMode && settingId != null) {
          response = await axios.patch(`${baseUrl}/${settingId}`, payload);
        } else {
          response = await axios.post(baseUrl, payload);
        }

        this.$emit("saved", response.data);
        this.closeModal();
      } catch (error) {
        console.error("Failed to save generation settings:", error);
        const message = error.response?.data?.message;
        this.errorMessage = Array.isArray(message)
          ? message.join(", ")
          : message || "Failed to save generation settings. Please try again.";
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>
