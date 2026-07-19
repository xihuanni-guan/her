<script setup lang="ts">
import { computed, ref, watch, onMounted } from 'vue'

interface Props {
  label: string
  value: number
  suffix?: string
  icon?: string
  accent?: 'amber' | 'blue' | 'green' | 'red'
  hint?: string
}

const props = withDefaults(defineProps<Props>(), {
  suffix: '',
  accent: 'amber',
})

const accentColors = {
  amber: { color: '#f59e0b', glow: 'rgba(245,158,11,0.25)' },
  blue: { color: '#3b82f6', glow: 'rgba(59,130,246,0.25)' },
  green: { color: '#10b981', glow: 'rgba(16,185,129,0.25)' },
  red: { color: '#ef4444', glow: 'rgba(239,68,68,0.25)' },
}

const displayValue = ref(0)
const animating = ref(false)

function animate() {
  if (animating.value) return
  animating.value = true
  const start = displayValue.value
  const end = props.value
  const duration = 800
  const startTime = performance.now()
  const step = (t: number) => {
    const p = Math.min(1, (t - startTime) / duration)
    const eased = 1 - Math.pow(1 - p, 3)
    displayValue.value = Math.round(start + (end - start) * eased)
    if (p < 1) requestAnimationFrame(step)
    else animating.value = false
  }
  requestAnimationFrame(step)
}

onMounted(animate)
watch(() => props.value, animate)

const color = computed(() => accentColors[props.accent])
</script>

<template>
  <div
    class="relative rounded-md p-5 overflow-hidden hover-card border"
    style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
  >
    <!-- 角标 -->
    <div
      class="absolute top-0 right-0 w-24 h-24 opacity-30"
      :style="{
        background: `radial-gradient(circle at top right, ${color.glow}, transparent 70%)`,
      }"
    ></div>

    <div class="flex items-start justify-between mb-3 relative">
      <span class="text-[11px] uppercase tracking-[0.15em]" style="color: var(--app-text-muted)">
        {{ label }}
      </span>
      <div
        v-if="icon"
        class="w-8 h-8 rounded flex items-center justify-center"
        :style="{ backgroundColor: color.glow }"
      >
        <el-icon :size="16" :color="color.color">
          <component :is="icon" />
        </el-icon>
      </div>
    </div>

    <div class="flex items-baseline gap-1.5 relative">
      <span
        class="font-mono font-semibold tabular-nums leading-none"
        :style="{ color: color.color, fontSize: '2.25rem' }"
      >
        {{ displayValue.toLocaleString() }}
      </span>
      <span v-if="suffix" class="text-sm" style="color: var(--app-text-muted)">{{ suffix }}</span>
    </div>

    <div v-if="hint" class="mt-2 text-[11px] font-mono" style="color: var(--app-text-dim)">
      {{ hint }}
    </div>
  </div>
</template>
