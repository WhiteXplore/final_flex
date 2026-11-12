<template>
  <div class="modal-overlay">
    <div class="modal-wrapper">
      <div class="modal-container max-w-[40vw]">
        <!-- Header -->
        <div class="modal-header gap-10">
          <div class="flex items-center gap-3">
            <!-- Icon -->
            <div class="glass-container">
              <icon name="circle-add2" class="text-white" />
            </div>

            <!-- Title -->
            <div>
              <h2 class="text-lg font-semibold text-white">Upload Courses</h2>

              <p class="text-xs text-green-100">
                Upload an Excel or CSV file containing the course list.
              </p>
            </div>
          </div>

          <icon
            :name="'circle-close3'"
            @click="$emit('close')"
            class="close-button-header"
          />
        </div>
        <div class="p-4">
          <div
            class="flex justify-center items-center cursor-pointer border-2 border-dashed border-gray-300 rounded-md p-8 w-full max-w-xl mx-auto h-32"
            :class="{ 'bg-gray-100': dragging }"
            @dragover.prevent="dragging = true"
            @dragleave.prevent="dragging = false"
            @drop.prevent="handleDrop"
            @click="triggerFileInput"
          >
            <div class="text-center">
              <p v-if="!file" class="text-gray-600">
                <span class="text-defaultGreen">Upload a file</span> or drag and
                drop<br />
                Excel / CSV (.xlsx, .xls, .csv) up to 10MB
              </p>
              <p v-else class="text-defaultGreen">
                File uploaded: {{ file.name }}
              </p>

              <input
                type="file"
                class="hidden"
                ref="fileInput"
                @change="handleFileUpload"
                accept=".csv, .xlsx, .xls"
              />
            </div>
          </div>
          <div class="flex w-full justify-center">
            <button class="btn-save-nobg mt-3" @click="downloadTemplate">
              Download Template
            </button>
          </div>

          <div class="w-full h-[1px] rounded-md bg-gray-200 mt-4"></div>

          <!-- Uploading Status -->
          <div
            v-if="uploading"
            class="text-defaultGreen text-sm flex items-center gap-2 mt-2"
          >
            <span
              class="animate-spin border-2 border-green-600 border-t-transparent rounded-full w-4 h-4"
            ></span>
            Uploading...
          </div>

          <!-- Duplicate course_code container -->
          <div
            v-if="duplicateCourseCodes.length"
            class="mt-3 rounded-lg border border-yellow-300 bg-yellow-50 p-3"
          >
            <p class="text-sm font-semibold text-yellow-800">
              These course codes already exist in the database:
            </p>

            <div class="mt-2 flex flex-wrap gap-2 max-h-28 overflow-y-auto">
              <span
                v-for="code in duplicateCourseCodes"
                :key="code"
                class="px-2 py-1 rounded-full bg-yellow-200 text-yellow-900 text-xs font-medium"
              >
                {{ code }}
              </span>
            </div>
          </div>

          <!-- Action Buttons -->
          <div class="tracking-wide flex justify-end gap-2 mt-4">
            <button class="btn-cancel" @click="$emit('close')">Cancel</button>
            <button
              class="btn-save"
              @click="submitUpload"
              :disabled="!file || uploading"
            >
              {{ uploading ? "Processing..." : "Upload" }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import * as XLSX from "xlsx";
import axios from "axios";
import { toast } from "vue3-toastify";
import { useFetchDataStore } from "../../../../store/fetch-data-store";
import icon from "@/assets/icon.vue";
export default {
  name: "UploadCoursesPage",
  components: {
    icon,
  },
  data() {
    return {
      file: null,
      dragging: false,
      uploading: false,
      parsedData: null,
      duplicateCourseCodes: [],
      possibleDuplicateCourses: [],
    };
  },

  methods: {
    downloadTemplate() {
      const templateData = [
        {
          "School Year": "2024-2025",
          Institute: "IC",
          Program: "BSIT",
          "Year Level": 1,
          Semester: 1,
          "Course Code": "IT 111",
          "Course Title": "Introduction to Computing",
          "Lecture Units": 2,
          "Laboratory Units": 1,
        },
      ];

      // Create worksheet
      const worksheet = XLSX.utils.json_to_sheet(templateData);

      // Set column widths
      worksheet["!cols"] = [
        { wch: 15 }, // School Year
        { wch: 15 }, // Institute
        { wch: 15 }, // Program
        { wch: 15 }, // Year Level
        { wch: 12 }, // Semester
        { wch: 18 }, // Course Code
        { wch: 40 }, // Course Title
        { wch: 18 }, // Lecture Units
        { wch: 20 }, // Laboratory Units
      ];

      // Create workbook
      const workbook = XLSX.utils.book_new();

      XLSX.utils.book_append_sheet(workbook, worksheet, "Courses Template");

      // Download Excel file
      XLSX.writeFile(workbook, "Courses_Upload_Template.xlsx");
    },
    triggerFileInput() {
      this.$refs.fileInput.click();
    },

    handleDrop(e) {
      const dt = e.dataTransfer;
      const files = dt.files;
      if (files.length) this.handleFileUpload({ target: { files } });
      this.dragging = false;
    },

    handleFileUpload(event) {
      const selected = event.target.files[0];
      if (!selected) return;

      this.file = selected;
      this.duplicateCourseCodes = [];

      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const data = new Uint8Array(e.target.result);
          const workbook = XLSX.read(data, { type: "array" });
          const worksheet = workbook.Sheets[workbook.SheetNames[0]];
          const json = XLSX.utils.sheet_to_json(worksheet, { defval: "" });

          if (!json.length) throw new Error("Empty file");

          const instituteMap = {
            IC: "Institute of Computing",
            ITED: "Institute of Teacher Education",
            IBPA: "Institute of Business and Public Affairs",
            IAAS: "Institute of Applied and Aquatic Sciences",
            IADS: "Institute of Advanced Studies",
          };

          const programMap = {
            // UNDERGRADUATE PROGRAMS
            BSIT: "Bachelor of Science in Information Technology",
            BSIS: "Bachelor of Science in Information Systems",
            BSAF: "Bachelor of Science in Agro-Forestry",
            BSFAS: "Bachelor of Science in Fisheries and Aquatic Sciences",
            BSFT: "Bachelor of Science in Food Technology",
            BSMB: "Bachelor of Science in Marine Biology",
            BPA: "Bachelor of Public Administration",
            BSDRM: "Bachelor of Science in Disaster Resiliency and Management",
            BSENTREP: "Bachelor of Science in Entrepreneurship",
            BSSW: "Bachelor of Science in Social Work",
            BSTM: "Bachelor of Science in Tourism Management",
            BSEDMATH: "Bachelor of Secondary Education Major in Math",
            BSEDSCI: "Bachelor of Secondary Education Major in Science",
            BSEDENG: "Bachelor of Secondary Education Major in English",
            BACOMM: "Bachelor of Arts in Communication",
            BTLED: "Bachelor of Technology and Livelihood Education",
            BPED: "Bachelor of Physical Education",
            GENSCI: "General Science Program",

            // SPEACIAL PROGRAM
            BSENTREPSPA:
              "Bachelor of Science in Entrepreneurship - Special Program for Adult Education",
            BPASPA:
              "Bachelor of Public Administration - Special Program for Adult Education",

            // MASTERS PROGRAMS
            MIT: "Master in Information Technology",
            MABE: "Master of Arts in Basic Education",
            MAEM: "Master of Arts in Educational Management",
            MFMAQTECH:
              "Master in Fisheries Management Major in Aquaculture Technology",
            MFMPROC: "Master in Fisheries Management Major in Fish Processing",
            MPA: "Master in Public Administration (USEP Consortium)",
            MSMB: "Master of Science in Marine Biodiversity",
            MSTBIO: "Master in Science Teaching Major in Biology",
            MSTGENSCI: "Master in  Science Teaching  Major in General Science",
            MSTMATH: "Master in Science Teaching Major in Mathematics",

            // PHD PROGRAMS
            PHDEDMGT: "Ph.D. in Educational Mangement",
          };

          this.parsedData = json.map((row) => {
            const [start, end] = String(row["School Year"] || "")
              .split("-")
              .map((y) => Number(String(y).trim()));

            return {
              curriculum_start_year: start,
              curriculum_end_year: end,
              institute_code: String(row.Institute || "").trim(),
              institute_name:
                instituteMap[String(row.Institute || "").trim()] || "",
              program_code: String(row.Program || "").trim(),
              program_name:
                programMap[String(row.Program || "").trim()] ||
                String(row.Program || "").trim(),
              course_level: Number(row["Year Level"]),
              course_semester: Number(row.Semester),
              course_code: String(row["Course Code"] || "").trim(),
              course_title: String(row["Course Title"] || "").trim(),
              course_lec: Number(row["Lecture Units"]),
              course_lab: Number(row["Laboratory Units"]),
            };
          });

          console.log("Transformed Data:", this.parsedData);
        } catch (err) {
          console.error("Error parsing file:", err);
          alert("Invalid or corrupted file.");
        }
      };

      reader.readAsArrayBuffer(selected);
    },

    async submitUpload() {
      if (!this.parsedData || !this.parsedData.length) {
        toast.warning("Please upload a valid file first!");
        return;
      }

      this.uploading = true;
      this.duplicateCourseCodes = [];
      this.possibleDuplicateCourses = [];

      try {
        const fetchDataStore = useFetchDataStore();

        // =========================================
        // FETCH EXISTING COURSES
        // =========================================

        await fetchDataStore.fetchCourses();

        const existingCourses = [...(fetchDataStore.courses || [])];

        // =========================================
        // NORMALIZATION
        // =========================================

        const normalizeCode = (value) =>
          String(value || "")
            .normalize("NFKC")
            .trim()
            .replace(/\s+/g, "")
            .toUpperCase();

        const normalizeTitle = (value) =>
          String(value || "")
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .toUpperCase()
            .replace(/[^A-Z0-9]/g, "");

        // =========================================
        // TITLE SIMILARITY
        // LEVENSHTEIN DISTANCE
        // =========================================

        const getTitleSimilarity = (valueA, valueB) => {
          const a = normalizeTitle(valueA);
          const b = normalizeTitle(valueB);

          if (!a || !b) return 0;
          if (a === b) return 1;

          const matrix = Array.from({ length: b.length + 1 }, () =>
            Array(a.length + 1).fill(0),
          );

          for (let i = 0; i <= a.length; i++) {
            matrix[0][i] = i;
          }

          for (let j = 0; j <= b.length; j++) {
            matrix[j][0] = j;
          }

          for (let j = 1; j <= b.length; j++) {
            for (let i = 1; i <= a.length; i++) {
              const cost = a[i - 1] === b[j - 1] ? 0 : 1;

              matrix[j][i] = Math.min(
                matrix[j][i - 1] + 1,
                matrix[j - 1][i] + 1,
                matrix[j - 1][i - 1] + cost,
              );
            }
          }

          const distance = matrix[b.length][a.length];

          return 1 - distance / Math.max(a.length, b.length);
        };

        // =========================================
        // COURSE IDENTITY
        // =========================================

        const isSameCourse = (uploaded, existing) => {
          const sameCode =
            normalizeCode(uploaded.course_code) ===
            normalizeCode(existing.course_code);

          const sameTitle =
            normalizeTitle(uploaded.course_title) ===
            normalizeTitle(existing.course_title);

          const sameLevel =
            Number(uploaded.course_level) === Number(existing.course_level);

          const sameSemester =
            Number(uploaded.course_semester) ===
            Number(existing.course_semester);

          return sameCode && sameTitle && sameLevel && sameSemester;
        };

        // =========================================
        // VALIDATION
        // =========================================

        const isValidCourse = (row) => {
          const courseCode = normalizeCode(row.course_code);
          const courseTitle = normalizeTitle(row.course_title);

          const semester = Number(row.course_semester);
          const level = Number(row.course_level);

          return (
            !!courseCode &&
            !!courseTitle &&
            String(row.course_semester ?? "").trim() !== "" &&
            String(row.course_level ?? "").trim() !== "" &&
            Number.isInteger(semester) &&
            semester > 0 &&
            Number.isInteger(level) &&
            level > 0 &&
            Number.isFinite(Number(row.course_lec)) &&
            Number.isFinite(Number(row.course_lab))
          );
        };

        const validParsedData = this.parsedData.filter(isValidCourse);

        const invalidCount = this.parsedData.length - validParsedData.length;

        // =========================================
        // EXACT DATABASE MATCHES
        // =========================================

        const duplicateInDatabase = validParsedData.filter((row) =>
          existingCourses.some((course) => isSameCourse(row, course)),
        );

        this.duplicateCourseCodes = [
          ...new Set(duplicateInDatabase.map((row) => row.course_code)),
        ];

        // =========================================
        // AUTOMATIC FUZZY COURSE MATCHING
        // =========================================

        // Stores uploaded row -> existing course record.
        // Minor spelling differences will reuse the existing ID.

        const fuzzyCourseMatches = new Map();
        const possibleDuplicates = [];

        validParsedData.forEach((row) => {
          // Exact match takes priority.
          const exactMatch = existingCourses.find((course) =>
            isSameCourse(row, course),
          );

          if (exactMatch) {
            return;
          }

          // Only compare courses with the same code, level and semester.
          const candidates = existingCourses
            .filter((course) => {
              const sameCode =
                normalizeCode(row.course_code) ===
                normalizeCode(course.course_code);

              const sameLevel =
                Number(row.course_level) === Number(course.course_level);

              const sameSemester =
                Number(row.course_semester) === Number(course.course_semester);

              return sameCode && sameLevel && sameSemester;
            })
            .map((course) => ({
              course,
              similarity: getTitleSimilarity(
                row.course_title,
                course.course_title,
              ),
            }))
            .filter(
              (item) =>
                normalizeTitle(row.course_title).length >= 12 &&
                normalizeTitle(item.course.course_title).length >= 12 &&
                item.similarity >= 0.92,
            )
            .sort((a, b) => b.similarity - a.similarity);

          if (!candidates.length) return;

          const bestMatch = candidates[0];
          const secondMatch = candidates[1];

          // If multiple candidates have nearly equal similarity,
          // do not automatically select an uncertain match.
          if (
            secondMatch &&
            bestMatch.similarity - secondMatch.similarity < 0.03
          ) {
            possibleDuplicates.push({
              uploaded_code: row.course_code,
              uploaded_title: row.course_title,
              candidates: candidates.map((item) => ({
                existing_id: item.course.course_id,
                existing_title: item.course.course_title,
                similarity: Math.round(item.similarity * 100),
              })),
            });

            return;
          }

          // Automatically reuse the best existing course.
          fuzzyCourseMatches.set(row, bestMatch.course);

          console.log("Fuzzy course match:", {
            uploaded: row.course_title,
            existing: bestMatch.course.course_title,
            existing_id: bestMatch.course.course_id,
            similarity: Math.round(bestMatch.similarity * 100) + "%",
          });
        });

        this.possibleDuplicateCourses = possibleDuplicates;

        // =========================================
        // STOP ONLY AMBIGUOUS MATCHES
        // =========================================

        if (possibleDuplicates.length > 0) {
          toast.warning(
            "Some courses have multiple possible matches. Please verify them before uploading.",
          );

          return;
        }

        // =========================================
        // CHECK DUPLICATES WITHIN EXCEL
        // =========================================

        const addedInThisBatch = [];
        const uploadDuplicateCodes = new Set();

        const filteredParsedData = validParsedData.filter((row) => {
          // Exact existing course.
          const existsInDatabase = existingCourses.some((course) =>
            isSameCourse(row, course),
          );

          if (existsInDatabase) return false;

          // Minor spelling difference with a confirmed best match.
          // Reuse existing course ID; do not insert another course.
          if (fuzzyCourseMatches.has(row)) return false;

          // Check duplicate within Excel.
          const existsInUpload = addedInThisBatch.some((course) =>
            isSameCourse(row, course),
          );

          if (existsInUpload) {
            uploadDuplicateCodes.add(row.course_code);
            return false;
          }

          addedInThisBatch.push(row);

          return true;
        });

        console.log("Existing courses:", existingCourses.length);
        console.log("Valid uploaded courses:", validParsedData.length);
        console.log("Exact database duplicates:", duplicateInDatabase);
        console.log("New courses to save:", filteredParsedData);
        console.log("Invalid courses:", invalidCount);

        // =========================================
        // INSTITUTES
        // =========================================

        const uniqueInstitutes = [
          ...new Map(
            validParsedData
              .filter((row) => row.institute_code)
              .map((row) => [row.institute_code, row]),
          ).values(),
        ];

        const instituteMap = new Map();

        for (const inst of uniqueInstitutes) {
          const res = await axios.post(
            process.env.VUE_APP_API_BASE_URL + "/institute/add-institute",
            {
              institute_code: inst.institute_code,
              institute_name: inst.institute_name,
            },
          );

          instituteMap.set(inst.institute_code, res.data.institute_id);
        }

        // =========================================
        // PROGRAMS + CURRICULUMS
        // =========================================

        const uniquePrograms = [
          ...new Map(
            validParsedData
              .filter(
                (row) =>
                  row.institute_code &&
                  row.program_code &&
                  row.curriculum_start_year &&
                  row.curriculum_end_year,
              )
              .map((row) => [
                `${row.institute_code}-${row.program_code}-${row.curriculum_start_year}-${row.curriculum_end_year}`,
                row,
              ]),
          ).values(),
        ];

        const programMap = new Map();
        const curriculumMap = new Map();

        for (const prog of uniquePrograms) {
          const programRes = await axios.post(
            process.env.VUE_APP_API_BASE_URL + "/programs/add-programs",
            {
              program_code: prog.program_code,
              program_name: prog.program_name,
              institute_id: instituteMap.get(prog.institute_code),
            },
          );

          const program = programRes.data;

          programMap.set(
            `${prog.institute_code}-${prog.program_code}`,
            program.program_id,
          );

          const curriculumKey = `${prog.institute_code}-${prog.program_code}-${prog.curriculum_start_year}-${prog.curriculum_end_year}`;

          if (!curriculumMap.has(curriculumKey)) {
            const curriculumRes = await axios.post(
              process.env.VUE_APP_API_BASE_URL + "/curriculums/add-curriculums",
              {
                curriculum_start_year: prog.curriculum_start_year,
                curriculum_end_year: prog.curriculum_end_year,
                institute_id: instituteMap.get(prog.institute_code),
                program_id: program.program_id,
              },
            );

            curriculumMap.set(curriculumKey, curriculumRes.data.curriculum_id);
          }
        }

        // =========================================
        // SAVE NEW COURSES
        // =========================================

        const newCourses = filteredParsedData.map((row) => ({
          course_level: Number(row.course_level),
          course_semester: Number(row.course_semester),
          course_code: normalizeCode(row.course_code),
          course_title: row.course_title.trim(),
          course_lec: Number(row.course_lec),
          course_lab: Number(row.course_lab),
        }));

        if (newCourses.length > 0) {
          await axios.post(
            process.env.VUE_APP_API_BASE_URL + "/courses/add-courses",
            newCourses,
          );
        }

        // =========================================
        // REFRESH COURSES
        // =========================================

        await fetchDataStore.fetchCourses();

        const allCourses = [...(fetchDataStore.courses || [])];

        // =========================================
        // MATCH COURSE IDS
        // =========================================

        const courseIdByRow = new Map();

        validParsedData.forEach((row) => {
          // 1. Exact match from existing or newly saved courses.
          const exactMatch = allCourses.find((course) =>
            isSameCourse(row, course),
          );

          if (exactMatch) {
            courseIdByRow.set(row, exactMatch.course_id);
            return;
          }

          // 2. Reuse existing ID for minor spelling differences.
          const fuzzyMatch = fuzzyCourseMatches.get(row);

          if (fuzzyMatch) {
            courseIdByRow.set(row, fuzzyMatch.course_id);
          }
        });

        // =========================================
        // CURRICULUM LINKS
        // =========================================

        const curriculumCourseLinks = [];
        const seenLinks = new Set();

        validParsedData.forEach((row) => {
          const curriculumKey = `${row.institute_code}-${row.program_code}-${row.curriculum_start_year}-${row.curriculum_end_year}`;

          const curriculum_id = curriculumMap.get(curriculumKey);
          const course_id = courseIdByRow.get(row);

          if (!curriculum_id || !course_id) return;

          // Include level and semester to avoid dropping
          // separate curriculum placements.
          const linkKey = `${curriculum_id}-${course_id}-${row.course_level}-${row.course_semester}`;

          if (seenLinks.has(linkKey)) return;

          seenLinks.add(linkKey);

          curriculumCourseLinks.push({
            curriculum_id,
            course_id,
            course_level: Number(row.course_level),
            course_semester: Number(row.course_semester),
          });
        });

        // =========================================
        // SAVE CURRICULUM LINKS
        // =========================================

        if (curriculumCourseLinks.length > 0) {
          await axios.post(
            process.env.VUE_APP_API_BASE_URL +
              "/curriculum-courses/submit-curriculum-courses",
            {
              links: curriculumCourseLinks,
              raw_payload: validParsedData,
            },
          );
        }

        // =========================================
        // TOAST NOTIFICATIONS
        // =========================================

        if (invalidCount > 0 && newCourses.length === 0) {
          toast.warning(
            "No new courses uploaded. Invalid entries were skipped.",
          );
        } else if (newCourses.length === 0) {
          toast.success(
            "All courses already exist. Existing course IDs were reused and curriculum links were processed.",
          );
        } else {
          toast.success(
            `${newCourses.length} new courses uploaded successfully. ${duplicateInDatabase.length} existing matches reused and ${invalidCount} invalid entries skipped.`,
          );
        }

        if (uploadDuplicateCodes.size > 0) {
          console.log("Duplicate entries within Excel:", [
            ...uploadDuplicateCodes,
          ]);
        }

        console.log("New courses:", newCourses);
        console.log("Curriculum links:", curriculumCourseLinks);
        console.log("Matched course IDs:", courseIdByRow);

        this.$emit("refresh");
        this.$emit("close");
      } catch (error) {
        console.error("Upload failed:", error);
        console.error("Server response:", error.response?.data);

        toast.error(error.response?.data?.message || "Upload failed.");
      } finally {
        this.uploading = false;
      }
    },
  },
};
</script>

<style scoped>
input[type="file"]:focus + div {
  outline: 2px dashed #22c55e;
  outline-offset: 2px;
}
</style>
