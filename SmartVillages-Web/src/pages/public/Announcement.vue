<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { Bot, ChevronRight, Search } from "lucide-vue-next";

import { getAnnouncementPage } from "@/services/announcement.api";
import { formatDate } from "@/shared/utils/format";

const rows = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 12;
const keyword = ref("");
const activeType = ref("all");

const typeMap = { 1: "村务", 2: "政策", 3: "民生", 4: "应急" };
const typeTabs = [
  { key: "all", label: "全部" },
  { key: "1", label: "村务" },
  { key: "2", label: "政策" },
  { key: "3", label: "民生" },
  { key: "4", label: "应急" },
];

const filteredRows = computed(() => {
  const q = keyword.value.trim().toLowerCase();
  return rows.value.filter((r) => {
    const matchType = activeType.value === "all" || String(r.type) === activeType.value;
    const matchText = !q || (r.title || "").toLowerCase().includes(q);
    return matchType && matchText;
  });
});

async function load(page = 1) {
  loading.value = true;
  try {
    const data = await getAnnouncementPage({ current: page, size });
    rows.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

function typeLabel(t) {
  return typeMap[t] ?? "公告";
}

function typeTagClass(t) {
  if (Number(t) === 4) return "sv-tag--rejected";
  if (Number(t) === 2) return "sv-tag--pending";
  if (Number(t) === 3) return "sv-tag--approved";
  return "sv-tag--processing";
}

onMounted(() => load());
</script>

<template>
  <div class="sv-page-shell">
    <header class="sv-page-head">
      <div>
        <h1>通知公告</h1>
        <span>村委通知、政策提醒与应急公示按发布时间集中归档展示。</span>
      </div>
      <RouterLink to="/assistant" class="sv-btn sv-btn--primary sv-btn--sm sv-btn--pill">
        <Bot :size="14" />
        <span>用 AI 检索解读</span>
      </RouterLink>
    </header>

    <div class="newsroom-toolbar">
      <div class="sv-segmented">
        <button
          v-for="tab in typeTabs"
          :key="tab.key"
          type="button"
          class="sv-segmented-btn"
          :class="{ active: activeType === tab.key }"
          @click="activeType = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>

      <div class="search-box">
        <Search :size="15" />
        <input v-model="keyword" type="text" placeholder="筛选当前页公告标题…" />
      </div>
    </div>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <template v-else-if="filteredRows.length">
      <div class="newsroom-list">
        <RouterLink
          v-for="item in filteredRows"
          :key="item.id"
          :to="`/announcements/${item.id}`"
          class="newsroom-row"
        >
          <div class="row-left">
            <span class="sv-tag" :class="typeTagClass(item.type)">{{ typeLabel(item.type) }}</span>
            <span v-if="Number(item.isTop) === 1" class="sv-tag sv-tag--disabled">置顶</span>
            <span class="row-title">{{ item.title }}</span>
          </div>
          <div class="row-right">
            <time class="sv-tabular">{{ formatDate(item.publishTime || item.createTime) }}</time>
            <ChevronRight :size="15" class="row-chevron" />
          </div>
        </RouterLink>
      </div>

      <div v-if="pages > 1" class="sv-pager">
        <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
        <span class="sv-pager-current">{{ current }}</span>
        <span class="sv-pager-total">/ {{ pages }}</span>
        <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
      </div>
    </template>

    <div v-else class="sv-card sv-empty">暂无匹配的已发布公告</div>
  </div>
</template>

<style scoped>
.newsroom-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 18px;
}

.search-box {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 36px;
  padding: 0 12px;
  border-radius: var(--radius-control);
  background: var(--surface-card);
  border: 1px solid var(--border-subtle);
  color: var(--ink-muted);
  min-width: 240px;
}

.search-box input {
  border: none;
  background: transparent;
  font-size: 13px;
  color: var(--ink-primary);
  width: 100%;
}

.search-box input:focus {
  outline: none;
}

.newsroom-list {
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-panel);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.newsroom-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 15px 20px;
  color: var(--ink-primary);
  border-bottom: 1px solid var(--border-hairline);
  transition: background 0.12s ease;
}

.newsroom-row:last-child {
  border-bottom: none;
}

.newsroom-row:hover {
  background: var(--surface-hover);
  color: var(--ink-primary);
}

.row-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}

.row-title {
  font-size: 14.5px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.newsroom-row:hover .row-title {
  color: var(--accent-cobalt);
}

.row-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.row-right time {
  font-size: 12.5px;
  color: var(--ink-muted);
}

.row-chevron {
  color: var(--ink-muted);
}

@media (max-width: 640px) {
  .search-box {
    width: 100%;
  }

  .newsroom-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
    padding: 14px 16px;
  }

  .row-left {
    flex-wrap: wrap;
  }

  .row-title {
    white-space: normal;
    flex: 1 0 100%;
  }
}
</style>
