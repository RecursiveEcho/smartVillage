<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink, RouterView, useRoute, useRouter } from "vue-router";
import {
  ArrowUpRight,
  Bot,
  ChevronLeft,
  ChevronRight,
  ClipboardList,
  FileCheck2,
  Flag,
  FolderOpen,
  Image as ImageIcon,
  LayoutDashboard,
  LogOut,
  MapPin,
  Megaphone,
  MessagesSquare,
  Users,
} from "lucide-vue-next";

import { logout as apiLogout } from "@/services/auth.api";
import { currentUser, ensureUser, invalidateUserCache } from "@/shared/auth/session";
import { removeToken } from "@/shared/auth/token";

const route = useRoute();
const router = useRouter();

const sidebarCollapsed = ref(false);

onMounted(async () => {
  await ensureUser();
  if (!currentUser.value) {
    router.replace("/login");
  }
});

const groups = [
  {
    label: "工作概览",
    items: [
      { to: "/cadre", label: "工作首页", icon: LayoutDashboard, exact: true },
      { to: "/cadre/tickets", label: "工单管理", icon: ClipboardList },
      { to: "/cadre/interactions", label: "留言处理", icon: MessagesSquare },
    ],
  },
  {
    label: "公开与内容",
    items: [
      { to: "/cadre/announcements", label: "公告管理", icon: Megaphone },
      { to: "/cadre/affairs", label: "公示事项", icon: FileCheck2 },
      { to: "/cadre/features", label: "风采管理", icon: ImageIcon },
      { to: "/cadre/media", label: "媒体管理", icon: FolderOpen },
    ],
  },
  {
    label: "基层台账",
    items: [
      { to: "/cadre/population", label: "人口台账", icon: Users },
      { to: "/cadre/house-land", label: "房屋土地", icon: MapPin },
      { to: "/cadre/party", label: "党建组织", icon: Flag },
    ],
  },
];

const pageTitle = computed(() => route.meta?.title || "干部工作台");

function isActive(item) {
  if (item.exact) return route.path === item.to;
  return route.path === item.to || route.path.startsWith(item.to + "/");
}

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value;
}

async function handleLogout() {
  try {
    await apiLogout();
  } catch {
    /* ignore */
  }
  removeToken();
  invalidateUserCache();
  router.replace("/login");
}
</script>

<template>
  <div class="linear-workspace" :class="{ collapsed: sidebarCollapsed }">
    <aside class="linear-sidebar">
      <div class="sidebar-brand">
        <RouterLink to="/" class="brand-link">
          <span class="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none">
              <path d="M4 10.5L12 4l8 6.5V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1v-8.5z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" />
            </svg>
          </span>
          <span class="brand-text">智慧乡村 · 干部端</span>
        </RouterLink>
      </div>

      <nav class="sidebar-nav" aria-label="干部工作台导航">
        <div v-for="group in groups" :key="group.label" class="nav-group">
          <div v-if="!sidebarCollapsed" class="nav-group-label">{{ group.label }}</div>
          <RouterLink
            v-for="item in group.items"
            :key="item.to"
            :to="item.to"
            class="nav-item"
            :class="{ active: isActive(item) }"
            :title="sidebarCollapsed ? item.label : undefined"
          >
            <component :is="item.icon" :size="16" :stroke-width="1.9" class="nav-icon" />
            <span class="nav-label">{{ item.label }}</span>
          </RouterLink>
        </div>
      </nav>

      <div class="sidebar-footer">
        <button
          type="button"
          class="collapse-btn"
          :title="sidebarCollapsed ? '展开导航' : '收起导航'"
          @click="toggleSidebar"
        >
          <ChevronRight v-if="sidebarCollapsed" :size="15" />
          <template v-else>
            <ChevronLeft :size="15" />
            <span>收起侧栏</span>
          </template>
        </button>
      </div>
    </aside>

    <div class="main-area">
      <header class="linear-topbar">
        <div class="topbar-breadcrumb">
          <span class="crumb-root">村务工作台</span>
          <span class="crumb-sep">/</span>
          <strong class="crumb-current">{{ pageTitle }}</strong>
        </div>

        <div class="topbar-right">
          <RouterLink to="/" class="sv-btn sv-btn--ghost sv-btn--sm">
            <ArrowUpRight :size="14" />
            <span>门户</span>
          </RouterLink>
          <RouterLink to="/assistant" class="sv-btn sv-btn--ghost sv-btn--sm">
            <Bot :size="14" />
            <span>AI 核验</span>
          </RouterLink>
          <RouterLink to="/profile" class="user-chip" title="账号设置">
            <span class="avatar-dot">{{ (currentUser?.username || "C")[0].toUpperCase() }}</span>
            <span class="user-name">{{ currentUser?.username }}</span>
            <span class="sv-tag sv-tag--processing">村干部</span>
          </RouterLink>
          <button type="button" class="sv-btn sv-btn--secondary sv-btn--sm" @click="handleLogout">
            <LogOut :size="13" />
            <span>退出</span>
          </button>
        </div>
      </header>

      <main class="content">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<style scoped>
.linear-workspace {
  display: flex;
  min-height: 100vh;
  background: var(--surface-canvas);
}

.linear-sidebar {
  width: var(--sidebar-w);
  flex-shrink: 0;
  background: var(--surface-subtle);
  border-right: 1px solid var(--border-hairline);
  display: flex;
  flex-direction: column;
  position: fixed;
  inset: 0 auto 0 0;
  z-index: 90;
  transition: width 0.18s cubic-bezier(0.16, 1, 0.3, 1);
}

.collapsed .linear-sidebar {
  width: 64px;
}

.sidebar-brand {
  height: var(--topbar-h);
  display: flex;
  align-items: center;
  padding: 0 14px;
  border-bottom: 1px solid var(--border-hairline);
}

.brand-link {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--ink-primary);
  width: 100%;
}

.brand-mark {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: var(--ink-primary);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.brand-text {
  font-size: 13.5px;
  font-weight: 700;
  letter-spacing: -0.02em;
  white-space: nowrap;
}

.collapsed .brand-text {
  display: none;
}

.sidebar-nav {
  flex: 1;
  padding: 12px 10px;
  overflow-y: auto;
  display: grid;
  gap: 14px;
  align-content: start;
}

.nav-group {
  display: grid;
  gap: 2px;
}

.nav-group-label {
  padding: 0 10px 4px;
  font-size: 11px;
  font-weight: 600;
  color: var(--ink-muted);
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 34px;
  padding: 0 10px;
  border-radius: 8px;
  color: var(--ink-secondary);
  font-size: 13.5px;
  font-weight: 540;
  transition: background 0.12s ease, color 0.12s ease;
}

.nav-item:hover {
  background: rgba(15, 23, 42, 0.05);
  color: var(--ink-primary);
}

.nav-item.active {
  background: var(--surface-card);
  color: var(--ink-primary);
  font-weight: 640;
  box-shadow: var(--shadow-sm), 0 0 0 1px var(--border-hairline);
}

.nav-icon {
  flex-shrink: 0;
}

.collapsed .nav-item {
  justify-content: center;
  padding: 0;
}

.collapsed .nav-label {
  display: none;
}

.sidebar-footer {
  padding: 10px;
  border-top: 1px solid var(--border-hairline);
}

.collapse-btn {
  width: 100%;
  height: 32px;
  border: 1px solid var(--border-hairline);
  background: var(--surface-card);
  color: var(--ink-secondary);
  border-radius: 8px;
  font-size: 12.5px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}

.collapse-btn:hover {
  color: var(--ink-primary);
  border-color: var(--border-subtle);
}

.main-area {
  flex: 1;
  margin-left: var(--sidebar-w);
  display: flex;
  flex-direction: column;
  min-width: 0;
  transition: margin-left 0.18s cubic-bezier(0.16, 1, 0.3, 1);
}

.collapsed .main-area {
  margin-left: 64px;
}

.linear-topbar {
  height: var(--topbar-h);
  background: rgba(251, 251, 253, 0.88);
  backdrop-filter: saturate(180%) blur(16px);
  border-bottom: 1px solid var(--border-hairline);
  position: sticky;
  top: 0;
  z-index: 50;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  gap: 16px;
}

.topbar-breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13.5px;
}

.crumb-root,
.crumb-sep {
  color: var(--ink-muted);
}

.crumb-current {
  color: var(--ink-primary);
  font-weight: 660;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 3px 6px 3px 4px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border-hairline);
  background: var(--surface-card);
  color: var(--ink-primary);
}

.avatar-dot {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--surface-obsidian);
  color: #ffffff;
  font-size: 11px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.user-name {
  font-size: 12.5px;
  font-weight: 600;
}

.content {
  flex: 1;
  padding: 24px 28px 48px;
  min-height: 0;
}

@media (max-width: 820px) {
  .linear-sidebar {
    width: 64px;
  }

  .brand-text,
  .nav-group-label,
  .nav-label,
  .user-name {
    display: none;
  }

  .nav-item {
    justify-content: center;
    padding: 0;
  }

  .main-area {
    margin-left: 64px;
  }

  .linear-topbar {
    padding: 0 14px;
  }

  .content {
    padding: 16px;
  }
}
</style>
