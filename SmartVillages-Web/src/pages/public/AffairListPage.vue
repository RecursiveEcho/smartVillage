<script setup>
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { ChevronRight } from "lucide-vue-next";

import { fetchPublicAffairPage } from "@/services/villageAffair.api";
import { formatDate } from "@/shared/utils/format";

const records = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 10;

async function load(page = 1) {
  loading.value = true;
  try {
    const data = await fetchPublicAffairPage({ current: page, size });
    records.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    records.value = [];
  } finally {
    loading.value = false;
  }
}

onMounted(() => load());
</script>

<template>
  <div class="sv-page-shell">
    <header class="sv-page-head">
      <div>
        <h1>村务公开</h1>
        <span>财务公开、项目公示与议事决议按时间归档，便于村民查阅监督。</span>
      </div>
    </header>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <template v-else-if="records.length">
      <div class="affair-ledger">
        <RouterLink
          v-for="row in records"
          :key="row.id"
          :to="`/affairs/${row.id}`"
          class="ledger-row"
        >
          <div class="row-main">
            <h2>{{ row.title }}</h2>
            <p v-if="row.summary" class="row-sum">{{ row.summary }}</p>
            <div class="row-meta">
              <span class="sv-tag sv-tag--approved">已公开</span>
              <span>{{ row.orgName || row.villageName || "村委会" }}</span>
              <time class="sv-tabular">{{ formatDate(row.publishTime || row.createTime) }}</time>
            </div>
          </div>
          <ChevronRight :size="16" class="row-chevron" />
        </RouterLink>
      </div>

      <div v-if="pages > 1" class="sv-pager">
        <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
        <span class="sv-pager-current">{{ current }}</span>
        <span class="sv-pager-total">/ {{ pages }}</span>
        <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
      </div>
    </template>

    <div v-else class="sv-card sv-empty">暂无村务公开事项</div>
  </div>
</template>

<style scoped>
.affair-ledger {
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-panel);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.ledger-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 20px 24px;
  color: inherit;
  border-bottom: 1px solid var(--border-hairline);
  transition: background 0.14s ease;
}

.ledger-row:last-child {
  border-bottom: none;
}

.ledger-row:hover {
  background: var(--surface-hover);
}

.row-main {
  min-width: 0;
  flex: 1;
}

.row-main h2 {
  margin: 0;
  font-size: 16.5px;
  font-weight: 680;
  letter-spacing: -0.015em;
  color: var(--ink-primary);
}

.ledger-row:hover .row-main h2 {
  color: var(--accent-cobalt);
}

.row-sum {
  margin: 6px 0 0;
  font-size: 13.5px;
  color: var(--ink-secondary);
  max-width: 68ch;
  line-height: 1.6;
}

.row-meta {
  margin-top: 10px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 12px;
  color: var(--ink-muted);
}

.row-chevron {
  color: var(--ink-muted);
  flex-shrink: 0;
}
</style>
