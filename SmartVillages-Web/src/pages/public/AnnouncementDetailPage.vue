<script setup>
import { ref, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import { ArrowLeft, Bot } from "lucide-vue-next";

import { getAnnouncementDetail } from "@/services/announcement.api";
import { formatDate } from "@/shared/utils/format";

const route = useRoute();
const item = ref(null);
const loading = ref(false);
const error = ref("");

const typeMap = { 1: "村务", 2: "政策", 3: "民生", 4: "应急" };
function typeLabel(t) {
  return typeMap[t] ?? "公告";
}

async function load() {
  loading.value = true;
  error.value = "";
  try {
    item.value = await getAnnouncementDetail(route.params.id);
  } catch {
    error.value = "加载失败或公告不存在";
  } finally {
    loading.value = false;
  }
}

watch(() => route.params.id, load, { immediate: true });
</script>

<template>
  <div class="sv-page-shell detail-shell">
    <div class="detail-nav">
      <RouterLink to="/announcements" class="sv-back-link">
        <ArrowLeft :size="15" />
        <span>返回通知公告</span>
      </RouterLink>
      <RouterLink
        v-if="item?.title"
        :to="{ path: '/assistant', query: { q: `请解读公告《${item.title}》的核心要求` } }"
        class="sv-btn sv-btn--primary sv-btn--sm sv-btn--pill"
      >
        <Bot :size="14" />
        <span>针对此公告向 AI 提问</span>
      </RouterLink>
    </div>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>
    <p v-else-if="error" class="sv-alert">{{ error }}</p>

    <article v-else-if="item" class="sv-article-card">
      <p class="sv-article-meta">
        <span class="sv-tag sv-tag--processing">{{ typeLabel(item.type) }}</span>
        <span v-if="Number(item.isTop) === 1" class="sv-tag sv-tag--disabled">置顶</span>
        <span v-if="Number(item.status) === 1" class="sv-tag sv-tag--approved">当前有效</span>
        <time class="sv-tabular">{{ formatDate(item.publishTime || item.createTime) }}</time>
      </p>
      <h1 class="sv-article-title">{{ item.title }}</h1>
      <div class="sv-article-body" v-html="item.content || ''" />
    </article>
  </div>
</template>

<style scoped>
.detail-shell {
  max-width: 820px;
}

.detail-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 18px;
}

.detail-nav .sv-back-link {
  margin-bottom: 0;
}
</style>
