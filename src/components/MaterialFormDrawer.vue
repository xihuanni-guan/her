<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '@/lib/api'
import type { Material, MaterialForm } from '@/types'
import { Upload, Plus, Delete, Star, Picture } from '@element-plus/icons-vue'

const props = defineProps<{
  modelValue: boolean
  material?: Material | null
}>()
const emit = defineEmits<{
  'update:modelValue': [boolean]
  saved: [Material]
}>()

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})

const isEdit = computed(() => !!props.material)
const saving = ref(false)
const uploading = ref(false)
const fileList = ref<File[]>([])

const form = ref<MaterialForm>({
  code: '',
  name: '',
  model: '',
  category: '',
  specification: '',
  stock_quantity: 0,
  low_stock_threshold: 5,
  location: '',
  remark: '',
})

const currentMaterial = ref<Material | null>(null)

watch(
  () => props.modelValue,
  (open) => {
    if (open) {
      if (props.material) {
        const m = props.material
        form.value = {
          code: m.code,
          name: m.name,
          model: m.model,
          category: m.category,
          specification: m.specification,
          stock_quantity: m.stock_quantity,
          low_stock_threshold: m.low_stock_threshold,
          location: m.location,
          remark: m.remark,
        }
        currentMaterial.value = m
      } else {
        form.value = {
          code: '',
          name: '',
          model: '',
          category: '',
          specification: '',
          stock_quantity: 0,
          low_stock_threshold: 5,
          location: '',
          remark: '',
        }
        currentMaterial.value = null
      }
      fileList.value = []
    }
  },
)

function handleFileChange(uploadFile: any) {
  fileList.value = uploadFile.fileList
    ? uploadFile.fileList.map((f: any) => f.raw).filter(Boolean)
    : []
}

async function handleSave() {
  if (!form.value.code.trim()) {
    ElMessage.warning('请填写备件编号')
    return
  }
  if (!form.value.name.trim()) {
    ElMessage.warning('请填写备件名称')
    return
  }
  saving.value = true
  try {
    let saved: Material
    if (isEdit.value && currentMaterial.value) {
      saved = await api.updateMaterial(currentMaterial.value.id, form.value)
      if (fileList.value.length) {
        saved = await api.uploadPhotos(currentMaterial.value.id, fileList.value)
      }
    } else {
      saved = await api.createMaterial(form.value)
      if (fileList.value.length) {
        saved = await api.uploadPhotos(saved.id, fileList.value)
      }
    }
    currentMaterial.value = saved
    ElMessage.success(isEdit.value ? '已更新' : '已新增备件')
    emit('saved', saved)
    visible.value = false
  } catch (e) {
    ElMessage.error((e as Error).message)
  } finally {
    saving.value = false
  }
}

async function deletePhoto(photoId: number) {
  if (!currentMaterial.value) return
  try {
    await ElMessageBox.confirm('确认删除该照片？', '提示', {
      type: 'warning',
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      center: true,
    })
    await api.deletePhoto(currentMaterial.value.id, photoId)
    currentMaterial.value = await api.getMaterial(currentMaterial.value.id)
    ElMessage.success('已删除')
  } catch (e) {
    if (e !== 'cancel') ElMessage.error((e as Error).message)
  }
}

async function setPrimary(photoId: number) {
  if (!currentMaterial.value) return
  try {
    await api.setPrimaryPhoto(currentMaterial.value.id, photoId)
    currentMaterial.value = await api.getMaterial(currentMaterial.value.id)
    ElMessage.success('已设为主图')
  } catch (e) {
    ElMessage.error((e as Error).message)
  }
}

function beforeUpload(file: File) {
  const ok = /\.(jpg|jpeg|png|bmp|webp)$/i.test(file.name)
  if (!ok) ElMessage.warning('仅支持 JPG/PNG/BMP/WEBP 格式')
  return ok
}

const uploadRef = ref()
</script>

<template>
  <el-drawer
    v-model="visible"
    :title="isEdit ? '编辑备件' : '新增备件'"
    direction="rtl"
    size="480px"
    :close-on-click-modal="false"
  >
    <div class="px-2 pb-4 space-y-5">
      <!-- 基本信息 -->
      <div>
        <h3 class="font-display text-xs font-semibold uppercase tracking-wider mb-3" style="color: var(--app-text-muted)">
          基本信息
        </h3>
        <el-form :model="form" label-position="top" class="material-form">
          <el-form-item label="备件编号" required>
            <el-input v-model="form.code" placeholder="如 BRG-6205" class="font-mono" />
          </el-form-item>
          <el-form-item label="备件名称" required>
            <el-input v-model="form.name" placeholder="如 深沟球轴承 6205" />
          </el-form-item>
          <div class="grid grid-cols-2 gap-3">
            <el-form-item label="型号">
              <el-input v-model="form.model" placeholder="6205-2RS" class="font-mono" />
            </el-form-item>
            <el-form-item label="分类">
              <el-input v-model="form.category" placeholder="轴承" />
            </el-form-item>
          </div>
          <el-form-item label="规格">
            <el-input v-model="form.specification" placeholder="25×52×15mm" />
          </el-form-item>
          <div class="grid grid-cols-2 gap-3">
            <el-form-item label="库存数量">
              <el-input-number v-model="form.stock_quantity" :min="0" class="!w-full" controls-position="right" />
            </el-form-item>
            <el-form-item label="低库存阈值">
              <el-input-number v-model="form.low_stock_threshold" :min="0" class="!w-full" controls-position="right" />
            </el-form-item>
          </div>
          <el-form-item label="存放位置">
            <el-input v-model="form.location" placeholder="A区-货架03-第2层" />
          </el-form-item>
          <el-form-item label="备注">
            <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="电机通用轴承" />
          </el-form-item>
        </el-form>
      </div>

      <!-- 照片管理 -->
      <div v-if="isEdit && currentMaterial">
        <h3 class="font-display text-xs font-semibold uppercase tracking-wider mb-3" style="color: var(--app-text-muted)">
          存量照片（{{ currentMaterial.photos.length }}）
        </h3>
        <div class="grid grid-cols-3 gap-2">
          <div
            v-for="photo in currentMaterial.photos"
            :key="photo.id"
            class="relative group rounded overflow-hidden border"
            style="border-color: var(--app-border-soft); aspect-ratio: 1"
          >
            <img :src="photo.url" class="w-full h-full object-cover" />
            <div
              v-if="photo.is_primary"
              class="absolute top-1 left-1 px-1 py-0.5 rounded text-[9px] font-mono uppercase"
              style="background: var(--app-amber); color: #0a0d12"
            >
              主图
            </div>
            <div
              class="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center gap-1"
              style="background: rgba(10,13,18,0.8)"
            >
              <el-button
                size="small"
                circle
                type="warning"
                @click="setPrimary(photo.id)"
                :disabled="photo.is_primary"
              >
                <el-icon><Star /></el-icon>
              </el-button>
              <el-button size="small" circle type="danger" @click="deletePhoto(photo.id)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
          </div>
        </div>
      </div>

      <!-- 新照片上传 -->
      <div>
        <h3 class="font-display text-xs font-semibold uppercase tracking-wider mb-3" style="color: var(--app-text-muted)">
          {{ isEdit ? '追加照片' : '备件照片' }}
          <span class="text-[10px] font-normal" style="color: var(--app-text-dim)">
            （将自动提取图像特征）
          </span>
        </h3>
        <el-upload
          ref="uploadRef"
          drag
          multiple
          :auto-upload="false"
          :before-upload="beforeUpload"
          :on-change="handleFileChange"
          accept=".jpg,.jpeg,.png,.bmp,.webp"
          list-type="picture"
        >
          <el-icon class="el-icon--upload" :size="32"><Upload /></el-icon>
          <div class="el-upload__text text-xs mt-1">
            拖拽到此处 或 <em style="color: var(--app-amber)">点击选择</em>
          </div>
          <template #tip>
            <div class="text-[10px] text-center" style="color: var(--app-text-dim)">
              支持 JPG / PNG / WEBP，可多选
            </div>
          </template>
        </el-upload>
      </div>
    </div>

    <template #footer>
      <div class="flex justify-end gap-2">
        <el-button @click="visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">
          {{ isEdit ? '保存修改' : '创建备件' }}
        </el-button>
      </div>
    </template>
  </el-drawer>
</template>

<style scoped>
.material-form :deep(.el-form-item__label) {
  font-size: 12px;
  color: var(--app-text-muted);
  padding-bottom: 4px;
}
</style>
