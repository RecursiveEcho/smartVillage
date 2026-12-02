<script setup>
import { computed } from "vue";
import { RouterLink, RouterView, useRouter } from "vue-router";
import {
  ArrowUpRight,
  Bot,
  FileText,
  Image as ImageIcon,
  LogIn,
  LogOut,
  Megaphone,
  MessageSquare,
} from "lucide-vue-next";

import { currentUser, invalidateUserCache } from "@/shared/auth/session";
import { isAuthenticated } from "@/shared/auth/guards";
import { removeToken } from "@/shared/auth/token";
import { logout as apiLogout } from "@/services/auth.api";

const router = useRouter();

const loggedIn = computed(() => isAuthenticated());
const user = computed(() => currentUser.value);

const navItems = [
  { to: "/announcements", label: "通知公告", icon: Megaphone },
  { to: "/affairs", label: "村务公开", icon: FileText },
  { to: "/assistant", label: "AI 核验", icon: Bot },
  { to: "/features", label: "乡村风采", icon: ImageIcon },
  { to: "/interactions", label: "互动交流", icon: MessageSquare },
];

const workbenchLink = computed(() => {
  const role = (user.value?.role || "").replace(/^ROLE_/i, "").toUpperCase();
  if (role === "ADMIN") return { to: "/admin", label: "管理后台" };
  if (role === "CADRE") return { to: "/cadre", label: "干部工作台" };
  if (role === "VILLAGER") return { to: "/village", label: "村民中心" };
  return null;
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
  <div class="sv-public-shell">
    <header class="sv-top-bar">
      <div class="sv-top-inner">
        <RouterLink to="/" class="sv-brand">
          <span class="sv-brand-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none">
              <path d="M4 10.5L12 4l8 6.5V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1v-8.5z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" />
            </svg>
          </span>
          <span class="sv-brand-name">智慧乡村</span>
        </RouterLink>

        <nav class="sv-nav" aria-label="主导航">
          <RouterLink v-for="item in navItems" :key="item.to" :to="item.to" class="sv-nav-link">
            <component :is="item.icon" :size="14" :stroke-width="1.9" />
            <span>{{ item.label }}</span>
          </RouterLink>
        </nav>

        <div class="sv-top-actions">
          <template v-if="loggedIn">
            <RouterLink v-if="workbenchLink" :to="workbenchLink.to" class="sv-workbench-pill">
              <span>{{ workbenchLink.label }}</span>
              <ArrowUpRight :size="13" :stroke-width="2" />
            </RouterLink>
            <RouterLink to="/profile" class="sv-avatar-btn" title="个人中心">
              <img v-if="user?.avatar" :src="user.avatar" alt="" />
              <span v-else>{{ (user?.username || "?")[0].toUpperCase() }}</span>
            </RouterLink>
            <button type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="handleLogout">
              <LogOut :size="14" :stroke-width="1.9" />
              <span>退出</span>
            </button>
          </template>
          <RouterLink v-else to="/login" class="sv-btn sv-btn--primary sv-btn--sm sv-btn--pill">
            <LogIn :size="13" :stroke-width="2" />
            <span>工作台登录</span>
          </RouterLink>
        </div>
      </div>
    </header>

    <main class="sv-main">
      <RouterView />
    </main>

    <footer class="sv-footer">
      <div class="sv-footer-inner">
        <div class="sv-footer-left">
          <strong>智慧乡村 · SmartVillages</strong>
          <span>村务公开 · 民生工单 · 基层台账 · AI 实时核验</span>
        </div>
        <div class="sv-footer-links">
          <RouterLink to="/announcements">通知公告</RouterLink>
          <RouterLink to="/affairs">村务公开</RouterLink>
          <RouterLink to="/assistant">AI 核验台</RouterLink>
          <RouterLink to="/features">乡村风采</RouterLink>
          <RouterLink to="/interactions">互动交流</RouterLink>
        </div>
      </div>
    </footer>
  </div>
</template>

<style>
@import "@/styles/theme.css";
</style>

<style scoped>
.sv-public-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--surface-canvas);
}

.sv-top-bar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(251, 251, 253, 0.84);
  backdrop-filter: saturate(180%) blur(18px);
  border-bottom: 1px solid var(--border-hairline);
}

.sv-top-inner {
  width: min(1200px, calc(100% - 40px));
  height: 56px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.sv-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: var(--ink-primary);
  font-weight: 700;
  font-size: 15px;
  letter-spacing: -0.02em;
  flex-shrink: 0;
}

.sv-brand:hover {
  color: var(--ink-primary);
}

.sv-brand-mark {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: var(--ink-primary);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.sv-nav {
  display: flex;
  align-items: center;
  gap: 4px;
  min-width: 0;
}

.sv-nav-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 12px;
  border-radius: var(--radius-pill);
  color: var(--ink-secondary);
  font-size: 13.5px;
  font-weight: 560;
  white-space: nowrap;
  transition: background 0.14s ease, color 0.14s ease;
}

.sv-nav-link:hover {
  background: rgba(15, 23, 42, 0.05);
  color: var(--ink-primary);
}

.sv-nav-link.router-link-active {
  background: var(--surface-card);
  color: var(--ink-primary);
  font-weight: 640;
  box-shadow: 0 1px 3px rgba(10, 11, 14, 0.08), 0 0 0 1px var(--border-hairline);
}

.sv-top-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.sv-workbench-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 30px;
  padding: 0 11px;
  border-radius: var(--radius-pill);
  background: var(--accent-cobalt-soft);
  color: var(--accent-cobalt);
  font-size: 12.5px;
  font-weight: 640;
  transition: background 0.14s ease;
}

.sv-workbench-pill:hover {
  background: rgba(37, 99, 235, 0.14);
  color: var(--accent-cobalt-hover);
}

.sv-avatar-btn {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  overflow: hidden;
  border: 1px solid var(--border-subtle);
  background: var(--surface-subtle);
  color: var(--ink-primary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
}

.sv-avatar-btn img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.sv-main {
  flex: 1;
}

.sv-footer {
  background: var(--surface-subtle);
  border-top: 1px solid var(--border-hairline);
  padding: 28px 20px;
}

.sv-footer-inner {
  width: min(1200px, 100%);
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
}

.sv-footer-left {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.sv-footer-left strong {
  font-size: 13.5px;
  color: var(--ink-primary);
}

.sv-footer-left span {
  font-size: 12.5px;
  color: var(--ink-muted);
}

.sv-footer-links {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 18px;
  font-size: 12.5px;
}

.sv-footer-links a {
  color: var(--ink-secondary);
}

.sv-footer-links a:hover {
  color: var(--ink-primary);
}

@media (max-width: 920px) {
  .sv-top-inner {
    height: auto;
    flex-wrap: wrap;
    padding: 10px 0;
    gap: 10px;
    width: calc(100% - 28px);
  }

  .sv-nav {
    order: 3;
    width: 100%;
    overflow-x: auto;
    padding-bottom: 2px;
  }

  .sv-top-actions {
    margin-left: auto;
  }
}

@media (max-width: 520px) {
  .sv-workbench-pill {
    display: none;
  }
}
</style>
