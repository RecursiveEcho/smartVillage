<script setup>
import { nextTick, onMounted, ref } from "vue";
import { RouterLink, useRoute } from "vue-router";
import {
  ArrowUpRight,
  Bot,
  CheckCircle2,
  Database,
  FileText,
  Plus,
  RefreshCw,
  Send,
  ShieldCheck,
  Terminal,
  User,
} from "lucide-vue-next";

import { askAiAssistant, checkAiHealth, extractAnnouncementId } from "@/services/ai.api";

const route = useRoute();

const healthState = ref("checking");
const sessionId = ref(createSessionId());
const inputText = ref("");
const sending = ref(false);
const messages = ref([]);
const threadEl = ref(null);

const presetQuestions = [
  "防汛隐患排查通知的主要要求是什么？",
  "村主干道亮化提升项目公告有哪些内容？",
  "村集体收支公示有什么安排？",
  "如果公告已经被下架，AI 还会继续回答吗？",
];

function createSessionId() {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return `sv-${crypto.randomUUID().slice(0, 12)}`;
  }
  return `sv-${Date.now().toString(36)}`;
}

async function refreshHealth() {
  healthState.value = "checking";
  try {
    const res = await checkAiHealth();
    healthState.value = res?.status === "ok" ? "online" : "offline";
  } catch {
    healthState.value = "offline";
  }
}

function resetConversation() {
  sessionId.value = createSessionId();
  messages.value = [];
}

function buildSourceItems(sources = []) {
  return (sources || []).map((url) => {
    const id = extractAnnouncementId(url);
    return {
      url,
      announcementId: id,
      label: id ? `公告原文 #${id}` : url,
    };
  });
}

async function scrollToBottom() {
  await nextTick();
  if (threadEl.value) {
    threadEl.value.scrollTop = threadEl.value.scrollHeight;
  }
}

async function sendMessage(preset) {
  const text = (typeof preset === "string" ? preset : inputText.value).trim();
  if (!text || sending.value) return;

  if (typeof preset !== "string") {
    inputText.value = "";
  }

  messages.value.push({
    id: `u-${Date.now()}`,
    role: "user",
    content: text,
  });
  await scrollToBottom();

  sending.value = true;
  try {
    const res = await askAiAssistant({
      message: text,
      sessionId: sessionId.value,
    });
    if (res?.session_id) {
      sessionId.value = res.session_id;
    }
    const sources = buildSourceItems(res?.sources);
    messages.value.push({
      id: `a-${Date.now()}`,
      role: "assistant",
      content: res?.answer || "未返回回答内容。",
      sources,
      verified: sources.length > 0,
    });
    healthState.value = "online";
  } catch (err) {
    messages.value.push({
      id: `e-${Date.now()}`,
      role: "error",
      content: err?.message || "请求 AI 公告服务失败，请稍后重试。",
    });
    await refreshHealth();
  } finally {
    sending.value = false;
    await scrollToBottom();
  }
}

function handleEnter(e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

onMounted(async () => {
  await refreshHealth();
  const initialQ = typeof route.query.q === "string" ? route.query.q.trim() : "";
  if (initialQ) {
    await sendMessage(initialQ);
  }
});
</script>

<template>
  <div class="ai-studio">
    <!-- Left Context Rail -->
    <aside class="studio-rail">
      <div class="rail-top">
        <div class="rail-title-row">
          <h1>AI 公告核验台</h1>
          <span
            class="sv-tag"
            :class="healthState === 'online' ? 'sv-tag--approved' : healthState === 'offline' ? 'sv-tag--rejected' : 'sv-tag--pending'"
          >
            {{ healthState === "online" ? "服务在线" : healthState === "offline" ? "服务离线" : "检测中" }}
          </span>
        </div>

        <div class="rail-actions">
          <button type="button" class="sv-btn sv-btn--primary sv-btn--sm" style="flex: 1" @click="resetConversation">
            <Plus :size="14" />
            <span>新建对话</span>
          </button>
          <button type="button" class="sv-btn sv-btn--secondary sv-btn--sm" title="重新检测服务状态" @click="refreshHealth">
            <RefreshCw :size="13" />
          </button>
        </div>

        <div class="session-pill">
          <span>会话 ID</span>
          <code class="sv-mono">{{ sessionId }}</code>
        </div>
      </div>

      <div class="rail-section">
        <h3>快捷核验问题</h3>
        <div class="preset-list">
          <button
            v-for="q in presetQuestions"
            :key="q"
            type="button"
            class="preset-btn"
            :disabled="sending"
            @click="sendMessage(q)"
          >
            {{ q }}
          </button>
        </div>
      </div>

      <div class="rail-section">
        <h3>实时核验链路</h3>
        <ul class="verify-steps">
          <li>
            <Database :size="14" />
            <span>Chroma 向量召回候选片段</span>
          </li>
          <li>
            <ShieldCheck :size="14" />
            <span>Java 接口核验 <code class="sv-mono">status == 1</code></span>
          </li>
          <li>
            <CheckCircle2 :size="14" />
            <span>附原文来源作答，过期自动拒答</span>
          </li>
        </ul>
      </div>

      <div v-if="healthState === 'offline'" class="offline-box">
        <div class="offline-head">
          <Terminal :size="13" />
          <strong>需启动本地 Agent（:8000）</strong>
        </div>
        <code>cd SmartVillages-Agent && uv run uvicorn app:app --reload --port 8000</code>
      </div>
    </aside>

    <!-- Right Main Thread Workspace -->
    <section class="studio-main">
      <div ref="threadEl" class="studio-thread">
        <div v-if="!messages.length" class="studio-empty">
          <div class="empty-badge">
            <Bot :size="22" :stroke-width="1.8" />
          </div>
          <h2>基于后端实时核验的村务公告问答</h2>
          <p>
            每一轮提问都会重新检索知识库，并向 Java 后端核对公告是否仍处于已发布状态。你可以点击左侧示例问题，或直接在下方输入咨询内容。
          </p>
          <div class="empty-grid">
            <button
              v-for="q in presetQuestions.slice(0, 3)"
              :key="q"
              type="button"
              class="empty-card"
              @click="sendMessage(q)"
            >
              <span>{{ q }}</span>
              <ArrowUpRight :size="14" />
            </button>
          </div>
        </div>

        <div v-else class="message-stream">
          <div v-for="m in messages" :key="m.id" class="msg-row" :class="`msg-row--${m.role}`">
            <div class="msg-avatar">
              <User v-if="m.role === 'user'" :size="15" />
              <Bot v-else :size="15" />
            </div>

            <div class="msg-content">
              <div class="msg-meta">
                <strong>{{ m.role === "user" ? "我的提问" : m.role === "error" ? "服务提示" : "SmartVillages AI" }}</strong>
                <span v-if="m.role === 'assistant'" class="sv-tag" :class="m.verified ? 'sv-tag--approved' : 'sv-tag--draft'">
                  {{ m.verified ? "已核验有效公告" : "无匹配有效公告" }}
                </span>
              </div>

              <div class="msg-body" :class="{ 'is-error': m.role === 'error' }">
                {{ m.content }}
              </div>

              <div v-if="m.sources?.length" class="source-row">
                <template v-for="src in m.sources" :key="src.url">
                  <RouterLink
                    v-if="src.announcementId"
                    :to="`/announcements/${src.announcementId}`"
                    class="source-chip"
                  >
                    <FileText :size="13" />
                    <span>{{ src.label }}</span>
                    <ArrowUpRight :size="12" />
                  </RouterLink>
                  <a v-else :href="src.url" target="_blank" rel="noreferrer" class="source-chip">
                    <FileText :size="13" />
                    <span>{{ src.label }}</span>
                    <ArrowUpRight :size="12" />
                  </a>
                </template>
              </div>
            </div>
          </div>

          <div v-if="sending" class="msg-row msg-row--assistant">
            <div class="msg-avatar"><Bot :size="15" /></div>
            <div class="msg-content">
              <div class="msg-loading">
                <span class="sv-spinner" />
                <span>正在检索向量库并向 Java 后端核验公告当前状态...</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="composer-dock">
        <form class="composer-box" @submit.prevent="sendMessage()">
          <textarea
            v-model="inputText"
            rows="2"
            placeholder="输入政策、防汛、补贴或村务公告问题（Enter 发送，Shift + Enter 换行）"
            :disabled="sending"
            @keydown="handleEnter"
          ></textarea>
          <button
            type="submit"
            class="sv-btn sv-btn--primary sv-btn--pill composer-send"
            :disabled="sending || !inputText.trim()"
          >
            <Send :size="14" />
            <span>{{ sending ? "核验中" : "发送" }}</span>
          </button>
        </form>
      </div>
    </section>
  </div>
</template>

<style scoped>
.ai-studio {
  display: grid;
  grid-template-columns: 290px minmax(0, 1fr);
  min-height: calc(100vh - 57px);
  background: var(--surface-canvas);
}

.studio-rail {
  background: var(--surface-subtle);
  border-right: 1px solid var(--border-hairline);
  padding: 20px 18px;
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.rail-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.rail-title-row h1 {
  margin: 0;
  font-size: 17px;
  font-weight: 720;
  letter-spacing: -0.02em;
}

.rail-actions {
  margin-top: 14px;
  display: flex;
  gap: 8px;
}

.session-pill {
  margin-top: 12px;
  padding: 8px 10px;
  border-radius: 9px;
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
  color: var(--ink-secondary);
}

.session-pill code {
  color: var(--ink-primary);
  font-size: 11.5px;
}

.rail-section h3 {
  margin: 0 0 10px;
  font-size: 12px;
  font-weight: 640;
  color: var(--ink-muted);
}

.preset-list {
  display: grid;
  gap: 6px;
}

.preset-btn {
  text-align: left;
  padding: 9px 11px;
  border-radius: 9px;
  border: 1px solid var(--border-hairline);
  background: var(--surface-card);
  color: var(--ink-primary);
  font-size: 12.5px;
  line-height: 1.45;
  transition: border-color 0.14s ease, background 0.14s ease;
}

.preset-btn:hover:not(:disabled) {
  border-color: var(--border-strong);
  background: var(--surface-hover);
}

.verify-steps {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 9px;
}

.verify-steps li {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  color: var(--ink-secondary);
}

.verify-steps code {
  font-size: 11px;
  background: rgba(15, 23, 42, 0.06);
  padding: 1px 5px;
  border-radius: 4px;
  color: var(--ink-primary);
}

.offline-box {
  margin-top: auto;
  padding: 12px;
  border-radius: 10px;
  background: var(--status-danger-bg);
  border: 1px solid rgba(220, 38, 38, 0.2);
  color: var(--status-danger);
  font-size: 12px;
}

.offline-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
}

.offline-box code {
  display: block;
  padding: 8px;
  border-radius: 6px;
  background: var(--surface-obsidian);
  color: #f8fafc;
  font-family: var(--font-mono);
  font-size: 11px;
  word-break: break-all;
}

.studio-main {
  display: flex;
  flex-direction: column;
  min-width: 0;
  height: calc(100vh - 57px);
}

.studio-thread {
  flex: 1;
  overflow-y: auto;
  padding: 32px 24px 20px;
}

.studio-empty {
  max-width: 680px;
  margin: 48px auto 0;
  text-align: center;
}

.empty-badge {
  width: 48px;
  height: 48px;
  margin: 0 auto 18px;
  border-radius: 14px;
  background: var(--surface-obsidian);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.studio-empty h2 {
  margin: 0;
  font-size: 26px;
  font-weight: 740;
  letter-spacing: -0.025em;
}

.studio-empty p {
  margin: 10px auto 0;
  max-width: 52ch;
  font-size: 14.5px;
  color: var(--ink-secondary);
}

.empty-grid {
  margin-top: 28px;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.empty-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 14px;
  padding: 15px;
  border-radius: 12px;
  border: 1px solid var(--border-hairline);
  background: var(--surface-card);
  color: var(--ink-primary);
  text-align: left;
  font-size: 13px;
  font-weight: 560;
  line-height: 1.5;
  box-shadow: var(--shadow-sm);
  transition: border-color 0.14s ease, transform 0.14s ease;
}

.empty-card:hover {
  border-color: var(--border-strong);
  transform: translateY(-2px);
}

.message-stream {
  max-width: 760px;
  margin: 0 auto;
  display: grid;
  gap: 22px;
}

.msg-row {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.msg-avatar {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: var(--surface-subtle);
  color: var(--ink-primary);
  border: 1px solid var(--border-hairline);
}

.msg-row--assistant .msg-avatar {
  background: var(--surface-obsidian);
  color: #ffffff;
  border-color: transparent;
}

.msg-content {
  flex: 1;
  min-width: 0;
}

.msg-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}

.msg-meta strong {
  font-size: 13px;
  font-weight: 660;
}

.msg-body {
  padding: 14px 16px;
  border-radius: 12px;
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  font-size: 14.5px;
  line-height: 1.75;
  white-space: pre-wrap;
  box-shadow: var(--shadow-sm);
}

.msg-row--user .msg-body {
  background: var(--surface-subtle);
  border-color: transparent;
  box-shadow: none;
}

.msg-body.is-error {
  background: var(--status-danger-bg);
  border-color: rgba(220, 38, 38, 0.22);
  color: var(--status-danger);
}

.source-row {
  margin-top: 10px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.source-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 11px;
  border-radius: var(--radius-pill);
  background: var(--accent-cobalt-soft);
  color: var(--accent-cobalt);
  font-size: 12.5px;
  font-weight: 600;
}

.source-chip:hover {
  background: rgba(37, 99, 235, 0.14);
}

.msg-loading {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  font-size: 13.5px;
  color: var(--ink-secondary);
}

.composer-dock {
  padding: 14px 24px 20px;
  background: linear-gradient(180deg, rgba(251, 251, 253, 0), var(--surface-canvas) 24%);
}

.composer-box {
  max-width: 760px;
  margin: 0 auto;
  display: flex;
  align-items: flex-end;
  gap: 10px;
  padding: 10px 10px 10px 16px;
  border-radius: 16px;
  background: var(--surface-card);
  border: 1px solid var(--border-subtle);
  box-shadow: var(--shadow-md);
}

.composer-box:focus-within {
  border-color: var(--accent-cobalt);
  box-shadow: 0 0 0 3px var(--accent-cobalt-soft), var(--shadow-md);
}

.composer-box textarea {
  flex: 1;
  border: none;
  background: transparent;
  resize: none;
  font-size: 14px;
  line-height: 1.55;
  color: var(--ink-primary);
  min-height: 44px;
  max-height: 120px;
}

.composer-box textarea:focus {
  outline: none;
}

.composer-send {
  min-height: 36px;
}

@media (max-width: 900px) {
  .ai-studio {
    grid-template-columns: 1fr;
  }

  .studio-rail {
    border-right: none;
    border-bottom: 1px solid var(--border-hairline);
  }

  .studio-main {
    height: auto;
    min-height: 70vh;
  }

  .empty-grid {
    grid-template-columns: 1fr;
  }
}
</style>
