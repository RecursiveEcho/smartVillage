<script setup>
import { onMounted, ref } from "vue";

import {
  getCadreInteractionMessagePage,
  markCadreInteractionMessageProcessing,
  replyCadreInteractionMessage,
} from "@/services/interaction.api";
import { showFlash } from "@/shared/ui/flash";
import { formatDate } from "@/shared/utils/format";
import SlideDrawer from "@/shared/ui/SlideDrawer.vue";

const rows = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 10;

const replyTarget = ref(null);
const replyContent = ref("");
const replyLoading = ref(false);

async function load(page = 1) {
  loading.value = true;
  try {
    const data = await getCadreInteractionMessagePage({ current: page, size });
    rows.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

function openReply(r) {
  replyTarget.value = r;
  replyContent.value = r.reply || "";
}

function cancelReply() {
  replyTarget.value = null;
  replyContent.value = "";
}

async function submitReply() {
  if (!replyContent.value.trim() || !replyTarget.value) return;
  replyLoading.value = true;
  try {
    await replyCadreInteractionMessage(replyTarget.value.id, { reply: replyContent.value.trim() });
    showFlash("已回复村民留言");
    cancelReply();
    load(current.value);
  } catch {
    showFlash("回复失败");
  } finally {
    replyLoading.value = false;
  }
}

async function markProcessing(r) {
  try {
    await markCadreInteractionMessageProcessing(r.id);
    showFlash("已标记为处理中");
    load(current.value);
  } catch {
    showFlash("操作失败");
  }
}

onMounted(() => load());
</script>

<template>
  <div>
    <div class="sv-manager-head">
      <div>
        <h2>留言处理</h2>
        <p>查看、标记并回复村民留言，让处理状态保持清楚。</p>
      </div>
    </div>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <div v-else class="sv-card sv-table-card">
      <div class="sv-table-wrap">
        <table class="sv-table">
          <thead>
            <tr>
              <th class="col-num">ID</th>
              <th>留言人</th>
              <th>内容</th>
              <th>状态</th>
              <th>时间</th>
              <th class="col-actions">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in rows" :key="r.id">
              <td class="col-num">{{ r.id }}</td>
              <td><strong>{{ r.username || r.createUser || "-" }}</strong></td>
              <td class="content-cell" :title="r.content">{{ r.content }}</td>
              <td>
                <span
                  class="sv-tag"
                  :class="r.status === 0 ? 'sv-tag--pending' : r.status === 1 ? 'sv-tag--processing' : 'sv-tag--approved'"
                >
                  {{ { 0: "待处理", 1: "处理中", 2: "已回复" }[r.status] ?? r.status }}
                </span>
              </td>
              <td class="sv-tabular">{{ formatDate(r.createTime) }}</td>
              <td class="col-actions">
                <button type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="openReply(r)">回复</button>
                <button v-if="r.status === 0" type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="markProcessing(r)">
                  标记处理中
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="!rows.length" class="sv-empty">暂无留言</div>
    </div>

    <div v-if="pages > 1" class="sv-pager">
      <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
      <span class="sv-pager-current">{{ current }}</span>
      <span class="sv-pager-total">/ {{ pages }}</span>
      <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
    </div>

    <SlideDrawer
      :open="!!replyTarget"
      title="回复村民留言"
      :subtitle="replyTarget ? `来自 ${replyTarget.username || replyTarget.createUser || '村民'}` : ''"
      width="480px"
      @close="cancelReply"
    >
      <div v-if="replyTarget" class="origin-msg">
        <span>原始留言</span>
        <p>{{ replyTarget.content }}</p>
      </div>
      <div class="sv-form-group" style="margin-top: 16px">
        <label class="sv-form-label required">回复内容</label>
        <textarea v-model="replyContent" class="sv-textarea" rows="5" placeholder="请输入回复内容..."></textarea>
      </div>

      <template #footer>
        <button type="button" class="sv-btn sv-btn--secondary" @click="cancelReply">取消</button>
        <button type="button" class="sv-btn sv-btn--primary" :disabled="replyLoading" @click="submitReply">
          {{ replyLoading ? "发送中..." : "发送回复" }}
        </button>
      </template>
    </SlideDrawer>
  </div>
</template>

<style scoped>
.content-cell { max-width: 280px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.origin-msg { padding: 14px; border-radius: 10px; background: var(--surface-subtle); }
.origin-msg span { display: block; font-size: 12px; color: var(--ink-muted); margin-bottom: 4px; }
.origin-msg p { margin: 0; font-size: 13.5px; line-height: 1.65; }
</style>
