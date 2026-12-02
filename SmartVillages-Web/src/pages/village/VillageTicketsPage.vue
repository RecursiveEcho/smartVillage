<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { ChevronRight, PlusCircle } from "lucide-vue-next";

import { fetchMyServiceTickets } from "@/services/village.api";
import { formatDate } from "@/shared/utils/format";

const rows = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 10;
const filterStatus = ref("all");

const STATUS_MAP = { 0: "待受理", 1: "处理中", 2: "已完成", 3: "已关闭" };
const filterTabs = [
  { key: "all", label: "全部" },
  { key: "0", label: "待受理" },
  { key: "1", label: "处理中" },
  { key: "2", label: "已完成" },
];

const filteredRows = computed(() => {
  if (filterStatus.value === "all") return rows.value;
  return rows.value.filter((r) => String(r.status) === filterStatus.value);
});

function statusClass(s) {
  if (s === 0) return "sv-tag--pending";
  if (s === 1) return "sv-tag--processing";
  if (s === 2) return "sv-tag--approved";
  return "sv-tag--closed";
}

async function load(page = 1) {
  loading.value = true;
  try {
    const data = await fetchMyServiceTickets({ current: page, size });
    rows.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

onMounted(() => load());
</script>

<template>
  <div>
    <div class="sv-manager-head">
      <div>
        <h2>我的工单</h2>
        <p>查看已提交的民生诉求与处理状态，点击任意记录查看时间轴详情。</p>
      </div>
      <RouterLink to="/village/tickets/new" class="sv-btn sv-btn--primary sv-btn--pill">
        <PlusCircle :size="15" />
        <span>提交工单</span>
      </RouterLink>
    </div>

    <div class="sv-filter-bar">
      <div class="sv-segmented">
        <button
          v-for="tab in filterTabs"
          :key="tab.key"
          type="button"
          class="sv-segmented-btn"
          :class="{ active: filterStatus === tab.key }"
          @click="filterStatus = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <div v-else-if="filteredRows.length" class="ticket-stream">
      <RouterLink
        v-for="r in filteredRows"
        :key="r.id"
        :to="`/village/tickets/${r.id}`"
        class="ticket-row"
      >
        <div class="row-main">
          <span class="sv-mono row-id">#{{ r.id }}</span>
          <strong class="row-title">{{ r.title }}</strong>
        </div>
        <div class="row-meta">
          <span class="sv-tag" :class="statusClass(r.status)">
            {{ STATUS_MAP[r.status] ?? r.status }}
          </span>
          <time class="sv-tabular">{{ formatDate(r.createTime) }}</time>
          <ChevronRight :size="15" class="row-chevron" />
        </div>
      </RouterLink>
    </div>

    <div v-else class="sv-card sv-empty">暂无匹配的工单记录</div>

    <div v-if="pages > 1" class="sv-pager">
      <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
      <span class="sv-pager-current">{{ current }}</span>
      <span class="sv-pager-total">/ {{ pages }}</span>
      <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
    </div>
  </div>
</template>

<style scoped>
.ticket-stream {
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-panel);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.ticket-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 15px 20px;
  color: var(--ink-primary);
  border-bottom: 1px solid var(--border-hairline);
  transition: background 0.12s ease;
}

.ticket-row:last-child {
  border-bottom: none;
}

.ticket-row:hover {
  background: var(--surface-hover);
  color: var(--ink-primary);
}

.row-main {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}

.row-id {
  font-size: 12px;
  color: var(--ink-muted);
  flex-shrink: 0;
}

.row-title {
  font-size: 14.5px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ticket-row:hover .row-title {
  color: var(--accent-cobalt);
}

.row-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.row-meta time {
  font-size: 12.5px;
  color: var(--ink-muted);
}

.row-chevron {
  color: var(--ink-muted);
}

@media (max-width: 640px) {
  .ticket-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
    padding: 14px 16px;
  }

  .row-title {
    white-space: normal;
  }
}
</style>
