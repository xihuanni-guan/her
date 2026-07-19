<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { Picture as PictureIcon, Location, WarningFilled } from '@element-plus/icons-vue'
import type { MaterialListItem } from '@/types'

const props = defineProps<{ material: MaterialListItem }>()
const router = useRouter()

const stockRatio = computed(() => {
  const ratio =
    props.material.low_stock_threshold > 0
      ? props.material.stock_quantity /
        Math.max(props.material.low_stock_threshold * 2, 1)
      : 1
  return Math.min(100, ratio * 100)
})

const stockColor = computed(() => {
  if (props.material.is_low_stock) return '#ef4444'
  if (stockRatio.value < 60) return '#f59e0b'
  return '#10b981'
})

function goDetail() {
  router.push(`/materials/${props.material.id}`)
}
</script>

<template>
  <div
    class="rounded-md overflow-hidden cursor-pointer hover-card border group"
    style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
    @click="goDetail"
  >
    <!-- 主图 -->
    <div class="relative aspect-[4/3] overflow-hidden tech-grid" style="background-color: var(--app-bg)">
      <img
        v-if="material.primary_photo_url"
        :src="material.primary_photo_url"
        :alt="material.name"
        class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
      />
      <div
        v-else
        class="w-full h-full flex flex-col items-center justify-center gap-2"
        style="color: var(--app-text-dim)"
      >
        <el-icon :size="36"><PictureIcon /></el-icon>
        <span class="text-xs">暂无图片</span>
      </div>

      <!-- 编号标签条 -->
      <div class="absolute top-0 left-0 right-0 flex items-center justify-between px-2 py-1.5">
        <span class="code-tag">{{ material.code }}</span>
        <span
          v-if="material.is_low_stock"
          class="flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded font-mono"
          style="background: rgba(239,68,68,0.2); color: #f87171; border: 1px solid rgba(239,68,68,0.4)"
        >
          <el-icon :size="10"><WarningFilled /></el-icon>
          低库存
        </span>
      </div>

      <!-- 库存徽标 -->
      <div
        class="absolute bottom-0 left-0 right-0 px-2 py-1.5 flex items-center justify-between"
        style="background: linear-gradient(180deg, transparent, rgba(10,13,18,0.9))"
      >
        <span class="text-[10px] uppercase tracking-wider" style="color: var(--app-text-dim)">
          库存
        </span>
        <span class="font-mono font-semibold text-sm" :style="{ color: stockColor }">
          {{ material.stock_quantity }}
        </span>
      </div>
    </div>

    <!-- 信息 -->
    <div class="p-3">
      <h3 class="font-medium text-sm leading-snug mb-1 truncate" :title="material.name">
        {{ material.name }}
      </h3>
      <div class="flex items-center gap-2 text-[11px] mb-2" style="color: var(--app-text-muted)">
        <span class="font-mono truncate">{{ material.model || '—' }}</span>
        <span v-if="material.category" class="px-1.5 py-0.5 rounded text-[10px]" style="background: var(--app-surface-2); color: var(--app-text-dim)">
          {{ material.category }}
        </span>
      </div>
      <div class="flex items-center gap-1 text-[11px]" style="color: var(--app-text-dim)">
        <el-icon :size="11"><Location /></el-icon>
        <span class="truncate">{{ material.location || '未指定位置' }}</span>
      </div>
    </div>
  </div>
</template>
