<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  score: number
  showLabel?: boolean
  height?: number
}

const props = withDefaults(defineProps<Props>(), {
  showLabel: true,
  height: 8,
})

const percent = computed(() => Math.round(props.score * 100))

// 渐变：低 → 琥珀 → 绿
const barColor = computed(() => {
  const p = percent.value
  if (p >= 90) return 'linear-gradient(90deg, #10b981, #34d399)'
  if (p >= 75) return 'linear-gradient(90deg, #f59e0b, #10b981)'
  if (p >= 50) return 'linear-gradient(90deg, #f59e0b, #fbbf24)'
  return 'linear-gradient(90deg, #6b7280, #f59e0b)'
})

const textColor = computed(() => {
  const p = percent.value
  if (p >= 90) return '#10b981'
  if (p >= 75) return '#34d399'
  if (p >= 50) return '#fbbf24'
  return '#9ca3af'
})
</script>

<template>
  <div class="w-full">
    <div v-if="showLabel" class="flex items-baseline justify-between mb-1.5">
      <span class="text-[10px] uppercase tracking-wider" style="color: var(--app-text-dim)">
        相似度
      </span>
      <span class="font-mono font-semibold text-sm tabular-nums" :style="{ color: textColor }">
        {{ percent }}<span class="text-[10px]" style="color: var(--app-text-dim)">%</span>
      </span>
    </div>
    <div
      class="w-full rounded-full overflow-hidden relative"
      :style="{ height: `${height}px`, backgroundColor: 'rgba(255,255,255,0.05)' }"
    >
      <div
        class="h-full rounded-full transition-all duration-700 ease-out relative"
        :style="{ width: `${percent}%`, background: barColor }"
      >
        <div
          v-if="percent >= 50"
          class="absolute inset-0 opacity-60"
          style="background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent); background-size: 200% 100%; animation: shimmer 2s linear infinite"
        ></div>
      </div>
    </div>
  </div>
</template>

<style scoped>
@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}
</style>
