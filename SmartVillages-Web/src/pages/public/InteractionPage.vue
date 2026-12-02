<script setup>
import { onMounted, reactive, ref } from "vue";
import { RouterLink } from "vue-router";
import { LogIn, MessageSquarePlus, MessagesSquare, Send } from "lucide-vue-next";

import { createInteractionMessage, getInteractionMessagePage } from "@/services/interaction.api";
import { formatDate } from "@/shared/utils/format";
import { currentUser } from "@/shared/auth/session";
import SlideDrawer from "@/shared/ui/SlideDrawer.vue";

const rows = ref([]);
const loading = ref(false);
const submitting = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 10;

const drawerOpen = ref(false);
const MESSAGE_TYPES = [
  { value: "consult", label: "咨询" },
  { value: "complaint", label: "投诉" },
  { value: "suggest", label: "建议" },
];

const form = reactive({ content: "", type: "consult" });
const formError = ref("");

async function loadMessages(page = 1) {
  loading.value = true;
  try {
    const data = await getInteractionMessagePage({ current: page, size });
    rows.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

function openComposer() {
  formError.value = "";
  drawerOpen.value = true;
}

async function submitMessage() {
  formError.value = "";
  if (!form.type) {
    formError.value = "请选择留言类型";
    return;
  }
  if (!form.content.trim()) {
    formError.value = "请输入留言内容";
    return;
  }
  submitting.value = true;
  try {
    await createInteractionMessage({
      content: form.content.trim(),
      type: form.type,
    });
    form.content = "";
    form.type = "consult";
    drawerOpen.value = false;
    await loadMessages(1);
  } catch (e) {
    formError.value = e?.message || "提交失败";
  } finally {
    submitting.value = false;
  }
}

onMounted(() => loadMessages());
</script>

<template>
  <div class="sv-page-shell interaction-shell">
    <header class="sv-page-head">
      <div>
        <h1>互动交流</h1>
        <span>公开留言会同步给村干部处理，回复内容将展示在对应留言下方。</span>
      </div>
      <button v-if="currentUser" type="button" class="sv-btn sv-btn--primary sv-btn--pill" @click="openComposer">
        <MessageSquarePlus :size="15" />
        <span>发表留言</span>
      </button>
      <RouterLink v-else to="/login" class="sv-btn sv-btn--primary sv-btn--pill">
        <LogIn :size="14" />
        <span>登录后留言</span>
      </RouterLink>
    </header>

    <div v-if="!currentUser" class="auth-banner">
      <div class="banner-left">
        <MessagesSquare :size="17" />
        <span>当前处于访客只读模式，登录演示账号即可提交咨询、建议或投诉。</span>
      </div>
      <RouterLink to="/login" class="sv-btn sv-btn--secondary sv-btn--sm">去登录</RouterLink>
    </div>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <template v-else-if="rows.length">
      <div class="discussion-feed">
        <article v-for="item in rows" :key="item.id" class="discussion-row">
          <div class="row-head">
            <div class="author-chip">
              <span class="author-dot">{{ (item.username || "U")[0].toUpperCase() }}</span>
              <strong>{{ item.username || "匿名用户" }}</strong>
            </div>
            <time class="sv-tabular">{{ formatDate(item.createTime) }}</time>
          </div>
          <p class="row-body">{{ item.content }}</p>
          <div v-if="item.reply" class="reply-callout">
            <span class="sv-tag sv-tag--approved">村干部回复</span>
            <p>{{ item.reply }}</p>
          </div>
        </article>
      </div>

      <div v-if="pages > 1" class="sv-pager">
        <button :disabled="current <= 1" @click="loadMessages(current - 1)">上一页</button>
        <span class="sv-pager-current">{{ current }}</span>
        <span class="sv-pager-total">/ {{ pages }}</span>
        <button :disabled="current >= pages" @click="loadMessages(current + 1)">下一页</button>
      </div>
    </template>

    <div v-else class="sv-card sv-empty">暂无公开留言</div>

    <SlideDrawer
      :open="drawerOpen"
      title="发表公开留言"
      subtitle="留言提交后将流转至村干部处理队列"
      @close="drawerOpen = false"
    >
      <div class="sv-form-group">
        <label class="sv-form-label required">留言类型</label>
        <div class="sv-segmented">
          <button
            v-for="item in MESSAGE_TYPES"
            :key="item.value"
            type="button"
            class="sv-segmented-btn"
            :class="{ active: form.type === item.value }"
            @click="form.type = item.value"
          >
            {{ item.label }}
          </button>
        </div>
      </div>

      <div class="sv-form-group">
        <label class="sv-form-label required">留言内容（{{ form.content.length }} 字）</label>
        <textarea
          v-model="form.content"
          class="sv-textarea"
          rows="6"
          placeholder="请写清楚具体地点、事项及希望协调的内容…"
        ></textarea>
      </div>

      <p v-if="formError" class="sv-alert">{{ formError }}</p>

      <template #footer>
        <button type="button" class="sv-btn sv-btn--secondary" @click="drawerOpen = false">取消</button>
        <button type="button" class="sv-btn sv-btn--primary" :disabled="submitting" @click="submitMessage">
          <Send :size="14" />
          <span>{{ submitting ? "提交中..." : "提交留言" }}</span>
        </button>
      </template>
    </SlideDrawer>
  </div>
</template>

<style scoped>
.interaction-shell {
  max-width: 860px;
}

.auth-banner {
  margin-bottom: 18px;
  padding: 13px 16px;
  border-radius: var(--radius-panel);
  background: var(--surface-subtle);
  border: 1px solid var(--border-hairline);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.banner-left {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13.5px;
  color: var(--ink-secondary);
}

.discussion-feed {
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-panel);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.discussion-row {
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-hairline);
}

.discussion-row:last-child {
  border-bottom: none;
}

.row-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;
}

.author-chip {
  display: inline-flex;
  align-items: center;
  gap: 9px;
}

.author-dot {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: var(--surface-obsidian);
  color: #ffffff;
  font-size: 11px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.author-chip strong {
  font-size: 14px;
  font-weight: 650;
}

.row-head time {
  font-size: 12px;
  color: var(--ink-muted);
}

.row-body {
  margin: 0;
  font-size: 14.5px;
  line-height: 1.75;
  color: var(--ink-primary);
  max-width: 72ch;
}

.reply-callout {
  margin-top: 12px;
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--surface-subtle);
  display: grid;
  gap: 6px;
}

.reply-callout p {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.65;
  color: var(--ink-secondary);
}
</style>
