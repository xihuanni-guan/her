import axios from 'axios'
import type {
  Material,
  MaterialForm,
  PaginatedMaterials,
  Stats,
  CompareResponse,
  CompareLogItem,
} from '@/types'

const http = axios.create({
  baseURL: '/',
  timeout: 60000,
})

http.interceptors.response.use(
  (resp) => resp,
  (err) => {
    const msg = err?.response?.data?.detail || err.message || '请求失败'
    return Promise.reject(new Error(msg))
  },
)

export const api = {
  // 备件库
  async listMaterials(params: {
    search?: string
    category?: string
    low_stock?: boolean
    page?: number
    page_size?: number
  }): Promise<PaginatedMaterials> {
    const { data } = await http.get<PaginatedMaterials>('/api/materials', { params })
    return data
  },

  async listCategories(): Promise<string[]> {
    const { data } = await http.get<string[]>('/api/materials/categories')
    return data
  },

  async getMaterial(id: number): Promise<Material> {
    const { data } = await http.get<Material>(`/api/materials/${id}`)
    return data
  },

  async createMaterial(form: MaterialForm): Promise<Material> {
    const { data } = await http.post<Material>('/api/materials', form)
    return data
  },

  async updateMaterial(id: number, form: Partial<MaterialForm>): Promise<Material> {
    const { data } = await http.put<Material>(`/api/materials/${id}`, form)
    return data
  },

  async deleteMaterial(id: number): Promise<void> {
    await http.delete(`/api/materials/${id}`)
  },

  async uploadPhotos(materialId: number, files: File[]): Promise<Material> {
    const form = new FormData()
    files.forEach((f) => form.append('files', f))
    const { data } = await http.post<Material>(
      `/api/materials/${materialId}/photos`,
      form,
      { headers: { 'Content-Type': 'multipart/form-data' } },
    )
    return data
  },

  async deletePhoto(materialId: number, photoId: number): Promise<void> {
    await http.delete(`/api/materials/${materialId}/photos/${photoId}`)
  },

  async setPrimaryPhoto(materialId: number, photoId: number): Promise<void> {
    await http.patch(`/api/materials/${materialId}/photos/${photoId}/primary`)
  },

  // 比对
  async compareImage(
    file: File,
    topK = 6,
    minScore = 0.1,
  ): Promise<CompareResponse> {
    const form = new FormData()
    form.append('file', file)
    const { data } = await http.post<CompareResponse>('/api/compare', form, {
      params: { top_k: topK, min_score: minScore },
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },

  async compareHistory(limit = 10): Promise<CompareLogItem[]> {
    const { data } = await http.get<CompareLogItem[]>('/api/compare/history', {
      params: { limit },
    })
    return data
  },

  // 统计
  async getStats(): Promise<Stats> {
    const { data } = await http.get<Stats>('/api/stats')
    return data
  },
}
