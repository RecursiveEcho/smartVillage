<script setup>
import { onMounted } from "vue";
import { RouterLink, RouterView, useRoute, useRouter } from "vue-router";
import {
  Bot,
  ClipboardList,
  Home,
  LogOut,
  MessagesSquare,
  PlusCircle,
} from "lucide-vue-next";

import { logout as apiLogout } from "@/services/auth.api";
import { currentUser, ensureUser, invalidateUserCache } from "@/shared/auth/session";
import { removeToken } from "@/shared/auth/token";

const route = useRoute();
const router = useRouter();

const menu = [
  { to: "/village", label: "服务首页", short: "首页", icon: Home, exact: true },
  { to: "/village/tickets", label: "我的工单", short: "工单", icon: ClipboardList, match: "tickets" },
  { to: "/village/tickets/new", label: "提交工单", short: "提单", icon: PlusCircle, match: "new" },
  { to: "/village/messages", label: "我的留言", short: "留言", icon: MessagesSquare },
  { to: "/assistant", label: "AI 核验", short: "AI", icon: Bot },
];

function tabActive(item) {
  const p = route.path.replace(/\/$/, "") || "/";
  if (item.exact) return p === "/village";
  if (item.match === "new") return p === "/village/tickets/new";
  if (item.match === "tickets") return p === "/village/tickets" || /^\/village\/tickets\/\d+$/.test(p);
  return p === item.to || p.startsWith(item.to + "/");
}

onMounted(async () => {
  await ensureUser();
  if (!currentUser.value) {
    router.replace("/login");
  }
});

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
  <div class="village-shell">
    <header class="village-topbar">
      <div class="top-inner">
        <RouterLink to="/" class="brand-link">
          <span class="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none">
              <path d="M4 10.5L12 4l8 6.5V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1v-8.5z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" />
            </svg>
          </span>
          <span>村民中心</span>
        </RouterLink>

        <nav class="tabs" aria-label="村民中心导航">
          <RouterLink
            v-for="m in menu"
            :key="m.to"
            :to="m.to"
            class="tab"
            :class="{ on: tabActive(m) }"
          >
            <component :is="m.icon" :size="14" :stroke-width="1.9" />
            <span>{{ m.label }}</span>
          </RouterLink>
        </nav>

        <div class="user-actions">
          <RouterLink to="/profile" class="avatar-link" title="账号设置">
            <img v-if="currentUser?.avatar" :src="currentUser.avatar" alt="" class="avatar-img" />
            <span v-else class="avatar-placeholder">{{ (currentUser?.username || "?")[0].toUpperCase() }}</span>
          </RouterLink>
          <span class="username">{{ currentUser?.username }}</span>
          <button type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="handleLogout">
            <LogOut :size="14" />
            <span>退出</span>
          </button>
        </div>
      </div>
    </header>

    <main class="main">
      <RouterView />
    </main>

    <!-- Mobile Sticky Bottom Tabbar -->
    <nav class="mobile-dock" aria-label="移动端快捷导航">
      <RouterLink
        v-for="m in menu"
        :key="m.to"
        :to="m.to"
        class="dock-item"
        :class="{ on: tabActive(m) }"
      >
        <component :is="m.icon" :size="18" :stroke-width="1.9" />
        <span>{{ m.short }}</span>
      </RouterLink>
    </nav>
  </div>
</template>

<style scoped>
.village-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--surface-canvas);
}

.village-topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  background: rgba(251, 251, 253, 0.85);
  backdrop-filter: saturate(180%) blur(18px);
  border-bottom: 1px solid var(--border-hairline);
}

.top-inner {
  max-width: 1120px;
  width: calc(100% - 40px);
  height: 56px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.brand-link {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: var(--ink-primary);
  font-size: 15px;
  font-weight: 700;
  letter-spacing: -0.02em;
  flex-shrink: 0;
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
}

.tabs {
  display: flex;
  align-items: center;
  gap: 4px;
}

.tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 12px;
  border-radius: var(--radius-pill);
  font-size: 13.5px;
  font-weight: 560;
  color: var(--ink-secondary);
  white-space: nowrap;
  transition: background 0.14s ease, color 0.14s ease;
}

.tab:hover {
  background: rgba(15, 23, 42, 0.05);
  color: var(--ink-primary);
}

.tab.on {
  background: var(--surface-card);
  color: var(--ink-primary);
  font-weight: 640;
  box-shadow: 0 1px 3px rgba(10, 11, 14, 0.08), 0 0 0 1px var(--border-hairline);
}

.user-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.avatar-link {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  overflow: hidden;
  border: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-placeholder {
  width: 100%;
  height: 100%;
  background: var(--surface-obsidian);
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
}

.username {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-primary);
}

.main {
  flex: 1;
  width: min(1060px, calc(100% - 40px));
  margin: 0 auto;
  padding: 32px 0 64px;
}

.mobile-dock {
  display: none;
}

@media (max-width: 768px) {
  .top-inner {
    width: calc(100% - 28px);
  }

  .tabs,
  .username {
    display: none;
  }

  .main {
    width: calc(100% - 28px);
    padding: 20px 0 84px;
  }

  .mobile-dock {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 60;
    height: 60px;
    padding: 0 8px;
    background: rgba(251, 251, 253, 0.94);
    backdrop-filter: saturate(180%) blur(18px);
    border-top: 1px solid var(--border-hairline);
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    align-items: center;
  }

  .dock-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 3px;
    color: var(--ink-secondary);
    font-size: 11px;
    font-weight: 560;
    padding: 6px 0;
  }

  .dock-item.on {
    color: var(--accent-cobalt);
    font-weight: 680;
  }
}
</style>
