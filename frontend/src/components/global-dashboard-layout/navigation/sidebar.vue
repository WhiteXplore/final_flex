<template>
  <!-- Mobile Floating Hamburger -->
  <button
    v-if="isMobile"
    @click="toggleSidebar"
    :class="{ hidden: isExpanded }"
    class="fixed top-4 left-4 z-[1001] h-12 w-12 rounded-xl bg-white flex items-center justify-center text-defaultGreen"
  >
    <icon name="burger" />
  </button>
  <div class="bg-defaultGreen h-screen flex animate-scaleUp z-0">
    <!-- Sidebar -->
    <div
      class="fixed top-0 left-0 h-screen bg-defaultGreen text-white p-1.5 transition-all duration-300 ease-in-out z-50"
      :class="[
        isMobile
          ? isExpanded
            ? 'translate-x-0 w-[280px]'
            : '-translate-x-full w-[280px]'
          : isExpanded
          ? 'w-[240px]'
          : 'w-[70px]',
      ]"
      v-if="user.role"
    >
      <!-- Toggle Sidebar -->
      <div @click="toggleSidebar" class="justify-end flex">
        <icon
          :name="'burger'"
          class="cursor-pointer"
          :class="{ 'flex w-full justify-center items-center  ': !isExpanded }"
        />
      </div>

      <!-- Logo and user info -->
      <div
        v-if="isExpanded"
        class="flex flex-row items-center justify-start gap-2 w-full p-2 rounded-md mt-1 bg-black/10 backdrop-blur-lg transition-all duration-200"
      >
        <img
          src="../../../assets/img/dnsc_logo.png"
          alt="Logo"
          class="w-10 rounded-lg border-white border"
        />

        <div class="flex flex-col leading-tight">
          <p class="text-sm font-medium">
            {{ user.first_name }}
          </p>

          <p class="text-[10px] font-normal tracking-wider">
            {{ user.position || user.role }}
          </p>
        </div>
      </div>

      <!-- <div v-if="isExpanded" class="w-full h-0.5 bg-[#fbfbfb] mt-4"></div> -->

      <!-- Dynamic Menu -->
      <div
        :class="[
          'flex flex-col justify-between tracking-wide text-[13px] w-full transition-all duration-200 ',
          isExpanded
            ? 'mt-4 h-[calc(100vh-120px)]'
            : 'mt-3 h-[calc(102vh-90px)]',
        ]"
      >
        <!-- TOP MENU -->
        <div class="flex flex-col gap-2 overflow-auto scrollbar-glass">
          <div v-for="item in topMenuItems" :key="item.name" class="w-full">
            <!-- Special sync item -->
            <div
              v-if="item.name === 'Class & Assigned Courses'"
              @click="syncProgramYearCourses(item.route)"
              class="flex items-center w-full gap-5 rounded-md transition-all duration-200 cursor-pointer select-none"
              :class="[
                $route.path.startsWith(item.route)
                  ? 'bg-white/95 text-defaultGreen shadow-lg p-2'
                  : 'text-white/90 hover:bg-white/10 hover:text-white p-2',
                !isExpanded ? 'justify-center h-8' : 'justify-start',
              ]"
            >
              <icon :name="item.icon" />
              <span v-show="isExpanded">{{ item.name }}</span>
            </div>

            <!-- Router Link -->
            <router-link
              v-else-if="!item.children"
              :to="item.route"
              class="flex items-center rounded-xl transition-all duration-300"
              :class="[
                $route.path.startsWith(item.route)
                  ? 'bg-white/5 backdrop-blur-xl border border-white/20 shadow-lg'
                  : 'border border-transparent hover:bg-white/5 hover:backdrop-blur-xl hover:border-white/20',

                isExpanded
                  ? 'w-full justify-start gap-3 px-1.5 py-1.5'
                  : 'w-10 h-10 mx-auto justify-center p-0',
              ]"
            >
              <!-- Icon Container -->
              <div
                class="flex items-center justify-center w-8 h-8 rounded-lg shrink-0 transition-all duration-300"
                :class="
                  $route.path.startsWith(item.route)
                    ? 'bg-white/80 backdrop-blur-xl border border-white/20 shadow-lg  shadow-inner text-defaultGreen'
                    : 'bg-white/10 text-white/90 group-hover:bg-white/20'
                "
              >
                <icon :name="item.icon" />
              </div>

              <!-- Menu Label -->
              <span
                v-show="isExpanded"
                class="text-sm text-white tracking-wide font-light"
              >
                {{ item.name }}
              </span>
            </router-link>

            <!-- Dropdown -->
            <div v-else>
              <!-- Dropdown Header -->
              <div
                @click="toggleDropdown(item.name)"
                class="flex items-center justify-between w-full rounded-xl cursor-pointer transition-all duration-300"
                :class="[
                  isDropdownOpen === item.name
                    ? 'bg-white/80 backdrop-blur-xl border border-white/20 shadow-lg  shadow-inner text-defaultGreen'
                    : 'border border-transparent hover:bg-white/10',

                  isExpanded
                    ? 'px-2 py-2'
                    : 'w-10 h-10 mx-auto justify-center p-0',
                ]"
              >
                <div
                  class="flex items-center"
                  :class="[
                    isExpanded ? 'justify-start gap-3' : 'justify-center',
                  ]"
                >
                  <!-- Icon Container -->
                  <div
                    class="flex items-center justify-center w-9 h-9 rounded-lg shrink-0 transition-all duration-300"
                    :class="
                      isDropdownOpen === item.name
                        ? 'bg-white/5 backdrop-blur-xl border border-white/20 shadow-lg rounded-b-nonen shadow-inner'
                        : 'bg-white/10 text-white/90'
                    "
                  >
                    <icon :name="item.icon" />
                  </div>

                  <!-- Menu Label -->
                  <span
                    v-show="isExpanded"
                    class="text-sm text-white tracking-wide font-light"
                  >
                    {{ item.name }}
                  </span>
                </div>

                <!-- Dropdown Arrow -->
                <icon
                  name="arrow-down"
                  v-show="isExpanded"
                  class="text-white/80 transition-transform duration-300"
                  :class="{ 'rotate-180': isDropdownOpen === item.name }"
                />
              </div>

              <!-- Dropdown Children -->
              <transition name="slide">
                <div
                  v-show="isDropdownOpen === item.name && isExpanded"
                  class="overflow-hidden bg-white/5 backdrop-blur-xl border-x border-b border-white/20 rounded-b-xl"
                >
                  <div class="max-h-[400px] overflow-y-auto py-1">
                    <router-link
                      v-for="(sub, index) in item.children"
                      :key="sub.name"
                      :to="sub.route"
                      class="flex items-center w-full py-2.5 pl-[54px] pr-3 text-[13px] transition-all duration-200 font-light"
                      :class="[
                        $route.path.startsWith(sub.route)
                          ? 'bg-white/15 text-white border-l-[3px] border-white'
                          : 'text-white/75 hover:bg-white/10 hover:text-white',
                        index === item.children.length - 1
                          ? 'rounded-b-lg'
                          : '',
                      ]"
                    >
                      {{ sub.name }}
                    </router-link>
                  </div>
                </div>
              </transition>
            </div>
          </div>
        </div>

        <!-- BOTTOM MENU -->
        <div class="flex flex-col gap-2">
          <div v-for="item in bottomMenuItems" :key="item.name" class="w-full">
            <!-- Single Menu Item -->
            <router-link
              v-if="!item.children"
              :to="item.route"
              class="flex items-center rounded-xl transition-all duration-300"
              :class="[
                $route.path.startsWith(item.route)
                  ? 'bg-white/5 backdrop-blur-xl border border-white/20 shadow-lg'
                  : 'border border-transparent hover:bg-white/10',

                isExpanded
                  ? 'w-full justify-start gap-3 px-1.5 py-1.5'
                  : 'w-10 h-10 mx-auto justify-center p-0',
              ]"
            >
              <!-- Icon Container -->
              <div
                class="flex items-center justify-center w-8 h-8 rounded-lg shrink-0 transition-all duration-300"
                :class="
                  $route.path.startsWith(item.route)
                    ? 'bg-white/80 backdrop-blur-xl border border-white/20 shadow-lg  shadow-inner text-defaultGreen'
                    : 'bg-white/10 text-white/90'
                "
              >
                <icon :name="item.icon" />
              </div>

              <!-- Menu Label -->
              <span
                v-show="isExpanded"
                class="text-sm text-white tracking-wide font-light"
              >
                {{ item.name }}
              </span>
            </router-link>

            <!-- Dropdown Menu -->
            <div v-else>
              <!-- Dropdown Header -->
              <div
                @click="toggleDropdown(item.name)"
                class="flex items-center cursor-pointer transition-all duration-300"
                :class="[
                  isExpanded
                    ? 'w-full justify-between rounded-xl px-2 py-1.5'
                    : 'w-10 h-10 mx-auto justify-center rounded-xl p-0',

                  isDropdownOpen === item.name && isExpanded
                    ? 'bg-white/5 backdrop-blur-xl border border-white/20 shadow-lg rounded-b-none'
                    : 'border border-transparent hover:bg-white/10 hover:backdrop-blur-xl hover:border-white/20',
                ]"
              >
                <div
                  class="flex items-center min-w-0"
                  :class="isExpanded ? 'justify-start gap-3' : 'justify-center'"
                >
                  <!-- Icon Container -->
                  <div
                    class="flex items-center justify-center w-8 h-8 rounded-lg shrink-0 transition-all duration-300"
                    :class="
                      isDropdownOpen === item.name
                        ? 'bg-white/80 backdrop-blur-xl border border-white/20 shadow-lg  shadow-inner text-defaultGreen'
                        : 'bg-white/10 text-white/90'
                    "
                  >
                    <icon :name="item.icon" />
                  </div>

                  <!-- Menu Label -->
                  <span
                    v-show="isExpanded"
                    class="text-sm text-white tracking-wide whitespace-nowrap"
                  >
                    {{ item.name }}
                  </span>
                </div>

                <!-- Dropdown Arrow -->
                <icon
                  name="arrow-down"
                  v-show="isExpanded"
                  class="text-white/80 transition-transform duration-300 shrink-0"
                  :class="{ 'rotate-180': isDropdownOpen === item.name }"
                />
              </div>

              <!-- Dropdown Children -->
              <transition name="dropdown">
                <div
                  v-show="isDropdownOpen === item.name && isExpanded"
                  class="overflow-hidden bg-white/[0.04] border-x border-b border-white/20 rounded-b-xl"
                >
                  <div class="max-h-[400px] overflow-y-auto py-1">
                    <router-link
                      v-for="(sub, index) in item.children"
                      :key="sub.name"
                      :to="sub.route"
                      class="flex items-center w-full py-2.5 pl-[54px] pr-3 text-[13px] font-medium transition-colors duration-150"
                      :class="[
                        $route.path.startsWith(sub.route)
                          ? 'bg-white/15 text-white border-l-[3px] border-white'
                          : 'text-white/75 hover:bg-white/10 hover:text-white',
                        index === item.children.length - 1
                          ? 'rounded-b-lg'
                          : '',
                      ]"
                    >
                      {{ sub.name }}
                    </router-link>
                  </div>
                </div>
              </transition>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Main Content -->

    <div
      :class="{
        'ml-0': isMobile,
        'ml-16': !isMobile && !isExpanded,
        'ml-60': !isMobile && isExpanded,
      }"
      class="flex-grow transition-all duration-300 pt-0 lg:pt-2 pb-0 min-h-screen rounded-t-lg overflow-hidden"
    >
      <slot>
        <div class="bg-white w-auto h-full rounded-t-lg shadow m-1 lg:mr-2">
          <adminTopbar />
          <router-view></router-view>
        </div>
      </slot>
    </div>
  </div>
</template>

<script>
import icon from "@/assets/icon.vue";
import adminTopbar from "./topbar.vue";
import axios from "axios";

export default {
  name: "AdminSidebar",
  components: { icon, adminTopbar },
  data() {
    return {
      isExpanded: window.innerWidth >= 768,
      isMobile: window.innerWidth < 768,
      isDropdownOpen: null,
      user: {},

      menuItemsByRole: {
        Admin: [
          {
            // title: "Home",
            title: "",
            items: [
              {
                name: "Dashboard",
                icon: "dashboard",
                route: "/admin-dashboard",
              },
            ],
          },
          {
            // title: "Records Management",
            title: "",
            items: [
              {
                name: "Setup",
                icon: "set-up",
                bottom: true,
                children: [
                  // { name: "Instructors", route: "/instructors" },

                  { name: "Curriculum", route: "/curriculum" },
                  { name: "Courses", route: "/courses" },
                  { name: "Departments", route: "/departments" },
                  { name: "Institutes", route: "/institutes" },
                  { name: "Generation Setting", route: "/generation-settings" },
                  { name: "Rooms", route: "/rooms" },
                  { name: "School Years", route: "/school-years" },
                  // { name: "System Overview", route: "/system-overview" },
                ],
              },
              {
                name: "Faculty List",
                icon: "faculty-list",
                route: "/instructors",
              },

              // {
              //   name: "Assigned Course",
              //   icon: "class-list",
              //   route: "/admin-assigned-courses",
              // },
              {
                name: "Year & Section",
                icon: "class-list",
                route: "/year-section",
              },
            ],
          },
          {
            // title: "Generation",
            title: "",
            items: [
              {
                icon: "faculty-loading",
                name: "Faculty Loading",
                route: "/faculty-loads",
              },
            ],
          },
          {
            // title: "Documents",
            title: "",
            items: [
              {
                icon: "prospectus",
                name: "Prospectus",
                route: "/report-curriculum-offers",
              },
            ],
          },
          {
            // title: "Documents",
            title: "",
            items: [
              {
                icon: "prospectus",
                name: "Pre-Assessment",
                route: "/pre-assessment",
              },
            ],
          },
          // {
          //   // title: "Documents",
          //   title: "",
          //   items: [
          //     {
          //       icon: "prospectus",
          //       name: "Post-Assessment",
          //       route: "/post-assessment",
          //     },
          //   ],
          // },
          {
            // title: "Accounts",
            title: "",

            items: [
              {
                name: "Users List",
                icon: "user-account",
                route: "/user-accounts",
                bottom: true,
              },
            ],
          },
        ],

        "Program Chairperson": [
          {
            title: "Home",
            items: [
              {
                name: "Dashboard",
                icon: "dashboard",
                route: "/progchair-dashboard",
              },
            ],
          },
          {
            title: "Record Management",
            items: [
              {
                name: "Setup",
                icon: "set-up",
                bottom: true,
                children: [
                  { name: "Courses", route: "/program-chair-courses" },
                  {
                    name: "Year & Section",
                    route: "/program-chair-year-section",
                  },
                  {
                    name: "Course Scheduling Plan",
                    route: "/program-chair-course-scheduling-plans",
                  },
                  // {
                  //   name: "Assign Course",
                  //   route: "/program-chair-assigned-courses",
                  // },
                ],
              },

              {
                name: "Faculty List",
                icon: "faculty-list",
                route: "/program-chair-faculty-list",
              },
              {
                name: "Year & Section",
                icon: "class-list",
                route: "/program-chair-class-assigned-classes",
              },
            ],
          },

          {
            title: "Load Management",
            items: [
              {
                name: "Generated Load",
                icon: "faculty-loading",
                route: "/program-final-schedules",
              },
            ],
          },
          {
            title: "Documents",
            items: [
              {
                name: "Faculty Expertise",
                icon: "expertise",
                route: "/faculty-expertise",
              },
            ],
          },
          {
            // title: "Documents",
            title: "",
            items: [
              {
                icon: "prospectus",
                name: "Pre-Assessment",
                route: "/prog-pre-assessment",
              },
            ],
          },

          {
            // title: "Documents",
            title: "",
            items: [
              {
                icon: "prospectus",
                name: "Prospectus",
                route: "/prog-report-curriculum-offers",
              },
            ],
          },
        ],

        "Department Chairperson": [
          {
            title: "Home",
            items: [
              {
                name: "Dashboard",
                icon: "dashboard",
                route: "/progchair-dashboard",
              },
            ],
          },
          {
            title: "Record Management",
            items: [
              {
                name: "Setup",
                icon: "set-up",
                bottom: true,
                children: [
                  { name: "Courses", route: "/program-chair-courses" },
                  {
                    name: "Year & Section",
                    route: "/program-chair-year-section",
                  },
                  // {
                  //   name: "Assign Course",
                  //   route: "/program-chair-assigned-courses",
                  // },
                ],
              },

              {
                name: "Faculty List",
                icon: "faculty-list",
                route: "/program-chair-faculty-list",
              },
              {
                name: "Year & Section",
                icon: "class-list",
                route: "/program-chair-class-assigned-classes",
              },
            ],
          },

          {
            title: "Load Management",
            items: [
              {
                name: "Generated Load",
                icon: "faculty-loading",
                route: "/program-final-schedules",
              },
            ],
          },
          {
            title: "Documents",
            items: [
              {
                name: "Faculty Expertise Overview",
                icon: "expertise",
                route: "/faculty-expertise",
              },
            ],
          },
        ],
        Coordinator: [
          {
            title: "Home",
            items: [
              {
                name: "Dashboard",
                icon: "dashboard",
                route: "/progchair-dashboard",
              },
            ],
          },
          {
            title: "Record Management",
            items: [
              {
                name: "Setup",
                icon: "set-up",
                bottom: true,
                children: [
                  { name: "Courses", route: "/program-chair-courses" },
                  {
                    name: "Year & Section",
                    route: "/program-chair-year-section",
                  },
                  // {
                  //   name: "Assign Course",
                  //   route: "/program-chair-assigned-courses",
                  // },
                ],
              },

              {
                name: "Faculty List",
                icon: "faculty-list",
                route: "/program-chair-faculty-list",
              },
            ],
          },

          {
            title: "Load Management",
            items: [
              {
                name: "Generated Load",
                icon: "faculty-loading",
                route: "/program-final-schedules",
              },
            ],
          },
          {
            title: "Documents",
            items: [
              {
                name: "Faculty Expertise Overview",
                icon: "expertise",
                route: "/faculty-expertise",
              },
            ],
          },
        ],

        Faculty: [
          {
            title: "Home",
            items: [
              {
                name: "Dashboard",
                icon: "dashboard",
                route: "/faculty-dashboard",
              },
            ],
          },
          {
            title: "My Load",
            items: [
              {
                name: "My Loading",
                icon: "users",
                route: "/faculty-load",
              },
            ],
          },
          {
            title: "Setting",
            items: [
              {
                name: "My Preference",
                icon: "setting",
                route: "/faculty-preference",
              },
            ],
          },
        ],
      },
    };
  },
  computed: {
    roleMenuSections() {
      return this.menuItemsByRole[this.user.role] || [];
    },
    topMenuItems() {
      return this.roleMenuSections.flatMap((section) =>
        section.items.filter((item) => !item.bottom),
      );
    },

    bottomMenuItems() {
      return this.roleMenuSections.flatMap((section) =>
        section.items.filter((item) => item.bottom),
      );
    },
  },

  watch: {
    "$route.path"(newPath) {
      this.expandDropdownForCurrentRoute(newPath);

      if (this.isMobile) {
        this.isExpanded = false;
        this.isDropdownOpen = null;
      }
    },
  },
  methods: {
    async syncProgramYearCourses(route) {
      try {
        const response = await axios.post(
          process.env.VUE_APP_API_BASE_URL +
            "/program-year-courses/sync-from-classes",
          { withCredentials: true },
        );
        console.log("Sync successful:", response.data);
        this.$router.push(route);
      } catch (error) {
        console.error("Failed to sync:", error);
      }
    },
    closeDropdown() {
      this.isDropdownOpen = null;
    },

    toggleSidebar() {
      this.isExpanded = !this.isExpanded;
      if (!this.isExpanded) {
        this.isDropdownOpen = null;
      }
    },
    toggleDropdown(name) {
      this.isExpanded = true;
      this.isDropdownOpen = this.isDropdownOpen === name ? null : name;
    },
    expandDropdownForCurrentRoute(path) {
      const allDropdownItems = [];
      this.roleMenuSections.forEach((section) => {
        allDropdownItems.push(...section.items);
      });
      for (const item of allDropdownItems) {
        if (item.children) {
          const match = item.children.find((child) =>
            path.startsWith(child.route),
          );
          if (match || path.startsWith(item.route)) {
            this.isExpanded = true;
            this.isDropdownOpen = item.name;
            break;
          }
        }
      }
    },
    async fetchUser() {
      try {
        const response = await axios.get(
          process.env.VUE_APP_API_BASE_URL + "/auth/me",
          {
            withCredentials: true,
          },
        );
        if (response.data) {
          this.user = response.data;
          console.log("Authenticated User:", this.user);
        } else {
          this.$router.push("/");
        }
      } catch (error) {
        console.error("Failed to fetch user:", error);
        this.$router.push("/");
      }
    },
    handleResize() {
      this.isMobile = window.innerWidth < 768;

      if (!this.isMobile) {
        this.isExpanded = true;
      }
    },
  },
  mounted() {
    this.fetchUser();
    this.expandDropdownForCurrentRoute(this.$route.path);

    window.addEventListener("resize", this.handleResize);
    this.handleResize();
  },

  beforeUnmount() {
    window.removeEventListener("resize", this.handleResize);
  },
};
</script>

<style scoped>
.transition-transform {
  transition: transform 0.1s ease;
}
.slide-enter-active,
.slide-leave-active {
  transition: all 0.1s ease;
}
.slide-enter-from,
.slide-leave-to {
  transform: translateY(-10px);
  opacity: 0;
}
.slide-enter-to,
.slide-leave-from {
  transform: translateY(0);
  opacity: 1;
}

/* 🌿 Glass Effect Scrollbar */
.scrollbar-glass::-webkit-scrollbar {
  width: 6px;
}

.scrollbar-glass::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(6px);
  border-radius: 10px;
}

.scrollbar-glass::-webkit-scrollbar-thumb {
  background: linear-gradient(
    180deg,
    rgba(255, 255, 255, 0.35),
    rgba(255, 255, 255, 0.15)
  );
  border-radius: 10px;
  backdrop-filter: blur(4px);
  box-shadow: inset 0 0 6px rgba(255, 255, 255, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.25);
}

.scrollbar-glass::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(
    180deg,
    rgba(255, 255, 255, 0.45),
    rgba(255, 255, 255, 0.25)
  );
}

/* 🦊 Firefox Support */
.scrollbar-glass {
  scrollbar-width: thin;
  scrollbar-color: rgba(255, 255, 255, 0.4) rgba(255, 255, 255, 0.1);
}
</style>
