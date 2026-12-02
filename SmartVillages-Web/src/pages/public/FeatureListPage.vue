<script setup>
import { onMounted, reactive, ref } from "vue";
import { RouterLink } from "vue-router";
import { ArrowUpRight, ImageOff } from "lucide-vue-next";

import { fetchFeaturePage } from "@/services/feature.api";
import { formatDate } from "@/shared/utils/format";

const records = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 9;
const brokenImages = reactive({});

function markBroken(id) {
  brokenImages[id] = true;
}

async function load(page = 1) {
  loading.value = true;
  try {
    const data = await fetchFeaturePage({ current: page, size });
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
        <h1>乡村风采</h1>
        <span>展示乡村建设、特色产业、公共活动与村庄风貌记录。</span>
      </div>
    </header>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <div v-else-if="records.length" class="editorial-gallery">
      <RouterLink
        v-for="(row, idx) in records"
        :key="row.id"
        :to="`/features/${row.id}`"
        class="gallery-item"
        :class="{ 'is-lead': idx === 0 }"
      >
        <div class="cover">
          <img
            v-if="row.cover && !brokenImages[row.id]"
            :src="row.cover"
            :alt="row.title"
            @error="markBroken(row.id)"
          />
          <div v-else class="sv-img-fallback cover-fallback">
            <ImageOff :size="22" :stroke-width="1.7" />
            <span>暂未提供有效封面图</span>
          </div>
        </div>
        <div class="item-body">
          <div class="item-meta">
            <time class="sv-tabular">{{ formatDate(row.createTime) }}</time>
            <ArrowUpRight :size="14" class="item-arrow" />
          </div>
          <h2>{{ row.title }}</h2>
        </div>
      </RouterLink>
    </div>

    <div v-else class="sv-card sv-empty">暂无风采展示</div>

    <div v-if="pages > 1" class="sv-pager">
      <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
      <span class="sv-pager-current">{{ current }}</span>
      <span class="sv-pager-total">/ {{ pages }}</span>
      <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
    </div>
  </div>
</template>

<style scoped>
.editorial-gallery {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.gallery-item {
  background: var(--surface-card);
  border-radius: var(--radius-bento);
  overflow: hidden;
  border: 1px solid var(--border-hairline);
  box-shadow: var(--shadow-sm);
  color: inherit;
  display: flex;
  flex-direction: column;
  transition: transform 0.16s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.16s ease, border-color 0.16s ease;
}

.gallery-item.is-lead {
  grid-column: span 2;
  display: grid;
  grid-template-columns: 1.25fr 1fr;
}

.gallery-item:hover {
  transform: translateY(-2px);
  border-color: var(--border-strong);
  box-shadow: var(--shadow-md);
}

.cover {
  aspect-ratio: 16 / 10;
  overflow: hidden;
  background: var(--surface-subtle);
}

.gallery-item.is-lead .cover {
  height: 100%;
  min-height: 280px;
}

.cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.cover-fallback {
  height: 100%;
  min-height: 0;
}

.item-body {
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 8px;
}

.item-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
  color: var(--ink-muted);
}

.item-arrow {
  color: var(--ink-muted);
}

.gallery-item h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ink-primary);
  line-height: 1.35;
}

.gallery-item.is-lead h2 {
  font-size: 24px;
}

.gallery-item:hover h2,
.gallery-item:hover .item-arrow {
  color: var(--accent-cobalt);
}

@media (max-width: 760px) {
  .editorial-gallery {
    grid-template-columns: 1fr;
  }

  .gallery-item.is-lead {
    grid-column: span 1;
    grid-template-columns: 1fr;
  }

  .gallery-item.is-lead .cover {
    min-height: 190px;
  }

  .gallery-item.is-lead h2 {
    font-size: 18px;
  }
}
</style>
