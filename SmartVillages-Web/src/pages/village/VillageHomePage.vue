<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import {
  ArrowRight,
  Bot,
  CheckCircle2,
  Clock,
  MessagesSquare,
  PlusCircle,
} from "lucide-vue-next";

import { fetchMyServiceTickets } from "@/services/village.api";
import { currentUser } from "@/shared/auth/session";
import { formatDate } from "@/shared/utils/format";

const latest = ref(null);
const loading = ref(true);

const STATUS_MAP = { 0: "待受理", 1: "处理中", 2: "已完成", 3: "已关闭" };

function statusClass(s) {
  if (s === 0) return "sv-tag--pending";
  if (s === 1) return "sv-tag--processing";
  if (s === 2) return "sv-tag--approved";
  return "sv-tag--closed";
}

const stepper = computed(() => {
  const s = Number(latest.value?.status ?? 0);
  if (s === 3) {
    return [
      { label: "已提交", done: true, active: false },
      { label: "已关闭归档", done: true, active: true },
    ];
  }
  return [
    { label: "村民提交", done: s >= 0, active: s === 0 },
    { label: "干部受理中", done: s >= 1, active: s === 1 },
    { label: "已办结反馈", done: s >= 2, active: s === 2 },
  ];
});

onMounted(async () => {
  try {
    const data = await fetchMyServiceTickets({ current: 1, size: 1 });
    latest.value = (data.records ?? [])[0] ?? null;
  } catch {
    latest.value = null;
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="village-home">
    <header class="vh-header">
      <div>
        <h1>你好，{{ currentUser?.username || "村民" }}</h1>
        <p>发起民生工单、跟踪干部受理结果，或直接向 AI 查询当前有效村务公告。</p>
      </div>
      <RouterLink to="/village/tickets/new" class="sv-btn sv-btn--primary sv-btn--pill">
        <PlusCircle :size="15" />
        <span>发起新的民生诉求</span>
      </RouterLink>
    </header>

    <!-- Active Ticket Stepper Card -->
    <section class="active-ticket-panel">
      <div class="panel-top">
        <h2>最近一次工单进度</h2>
        <RouterLink to="/village/tickets" class="panel-link">
          <span>全部工单</span>
          <ArrowRight :size="13" />
        </RouterLink>
      </div>

      <div v-if="loading" class="sv-loading-inline">
        <span class="sv-spinner" /> 同步进度中...
      </div>

      <div v-else-if="latest" class="latest-body">
        <div class="latest-title-row">
          <div>
            <h3>{{ latest.title }}</h3>
            <time class="sv-tabular">提交于 {{ formatDate(latest.createTime) }}</time>
          </div>
          <div class="latest-actions">
            <span class="sv-tag" :class="statusClass(latest.status)">
              {{ STATUS_MAP[latest.status] ?? latest.status }}
            </span>
            <RouterLink :to="`/village/tickets/${latest.id}`" class="sv-btn sv-btn--secondary sv-btn--sm">
              查看详情
            </RouterLink>
          </div>
        </div>

        <div class="stepper-track">
          <div
            v-for="(st, idx) in stepper"
            :key="st.label"
            class="stepper-node"
            :class="{ 'is-done': st.done, 'is-active': st.active }"
          >
            <CheckCircle2 v-if="st.done && !st.active" :size="15" />
            <Clock v-else :size="15" />
            <span>{{ idx + 1 }}. {{ st.label }}</span>
          </div>
        </div>
      </div>

      <div v-else class="empty-prompt">
        <p>目前还没有提交过民生工单，遇到修路、路灯、补贴或生活协调需求时可随时提交。</p>
        <RouterLink to="/village/tickets/new" class="sv-btn sv-btn--accent sv-btn--sm sv-btn--pill">
          提交第一条工单
        </RouterLink>
      </div>
    </section>

    <!-- Asymmetric 2-Column Utility Strip -->
    <section class="utility-split">
      <RouterLink to="/assistant" class="utility-tile is-obsidian">
        <div class="tile-icon">
          <Bot :size="18" />
        </div>
        <div>
          <strong>AI 公告实时核验问答</strong>
          <p>用自然语言查询补贴、防汛与村务通知，答案均经后端 status=1 核验并附原文链接。</p>
        </div>
        <ArrowRight :size="16" class="tile-arrow" />
      </RouterLink>

      <RouterLink to="/village/messages" class="utility-tile">
        <div class="tile-icon is-light">
          <MessagesSquare :size="18" />
        </div>
        <div>
          <strong>我的公开留言与回复</strong>
          <p>查看个人在互动交流区提交的咨询、建议及村干部的办理答复。</p>
        </div>
        <ArrowRight :size="16" class="tile-arrow" />
      </RouterLink>
    </section>
  </div>
</template>

<style scoped>
.village-home {
  display: grid;
  gap: 20px;
}

.vh-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--border-hairline);
}

.vh-header h1 {
  margin: 0;
  font-size: clamp(26px, 3.4vw, 34px);
  font-weight: 760;
  letter-spacing: -0.03em;
}

.vh-header p {
  margin: 6px 0 0;
  font-size: 14px;
  color: var(--ink-secondary);
}

.active-ticket-panel {
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-bento);
  padding: 24px;
  box-shadow: var(--shadow-md);
}

.panel-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 18px;
}

.panel-top h2 {
  margin: 0;
  font-size: 16px;
  font-weight: 680;
}

.panel-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  font-weight: 600;
  color: var(--accent-cobalt);
}

.latest-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 14px;
}

.latest-title-row h3 {
  margin: 0 0 4px;
  font-size: 18px;
  font-weight: 700;
}

.latest-title-row time {
  font-size: 12.5px;
  color: var(--ink-muted);
}

.latest-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.stepper-track {
  margin-top: 20px;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.stepper-node {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--surface-subtle);
  color: var(--ink-muted);
  font-size: 13px;
  font-weight: 600;
}

.stepper-node.is-done {
  background: var(--status-ok-bg);
  color: var(--status-ok);
}

.stepper-node.is-active {
  background: var(--status-info-bg);
  color: var(--status-info);
}

.empty-prompt {
  padding: 18px;
  border-radius: 12px;
  background: var(--surface-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 14px;
}

.empty-prompt p {
  margin: 0;
  font-size: 13.5px;
  color: var(--ink-secondary);
}

.utility-split {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 16px;
}

.utility-tile {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 22px;
  border-radius: var(--radius-bento);
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  color: var(--ink-primary);
  box-shadow: var(--shadow-sm);
  transition: transform 0.16s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.16s ease;
}

.utility-tile:hover {
  transform: translateY(-2px);
  border-color: var(--border-strong);
  color: var(--ink-primary);
}

.utility-tile.is-obsidian {
  background: var(--surface-obsidian);
  color: var(--ink-inverse);
  border-color: transparent;
  box-shadow: var(--shadow-lg);
}

.utility-tile.is-obsidian:hover {
  color: var(--ink-inverse);
}

.tile-icon {
  width: 40px;
  height: 40px;
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.12);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.tile-icon.is-light {
  background: var(--surface-subtle);
  color: var(--ink-primary);
}

.utility-tile strong {
  display: block;
  font-size: 15.5px;
  font-weight: 680;
}

.utility-tile p {
  margin: 4px 0 0;
  font-size: 13px;
  color: var(--ink-secondary);
  line-height: 1.55;
}

.utility-tile.is-obsidian p {
  color: rgba(248, 250, 252, 0.72);
}

.tile-arrow {
  margin-left: auto;
  flex-shrink: 0;
  opacity: 0.65;
}

@media (max-width: 780px) {
  .stepper-track,
  .utility-split {
    grid-template-columns: 1fr;
  }
}
</style>
