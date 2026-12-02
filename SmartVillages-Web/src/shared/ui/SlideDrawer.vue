<script setup>
import { onBeforeUnmount, onMounted } from "vue";
import { X } from "lucide-vue-next";

defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: "" },
  subtitle: { type: String, default: "" },
  width: { type: String, default: "520px" },
});

const emit = defineEmits(["close"]);

function handleKeydown(e) {
  if (e.key === "Escape") {
    emit("close");
  }
}

onMounted(() => window.addEventListener("keydown", handleKeydown));
onBeforeUnmount(() => window.removeEventListener("keydown", handleKeydown));
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="sv-drawer-mask" @click.self="emit('close')">
      <aside class="sv-drawer" :style="{ maxWidth: width }" role="dialog" :aria-label="title">
        <header class="sv-drawer-header">
          <div>
            <h3>{{ title }}</h3>
            <p v-if="subtitle" class="sv-drawer-subtitle">{{ subtitle }}</p>
          </div>
          <button type="button" class="sv-drawer-close" aria-label="关闭抽屉" @click="emit('close')">
            <X :size="16" :stroke-width="2" />
          </button>
        </header>
        <div class="sv-drawer-body">
          <slot />
        </div>
        <footer v-if="$slots.footer" class="sv-drawer-footer">
          <slot name="footer" />
        </footer>
      </aside>
    </div>
  </Teleport>
</template>
