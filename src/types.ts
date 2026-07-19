/** 与后端对齐的类型定义 */
export interface MaterialPhoto {
  id: number
  material_id: number
  filename: string
  url: string
  is_primary: boolean
  created_at: string
}

export interface Material {
  id: number
  code: string
  name: string
  model: string
  category: string
  specification: string
  stock_quantity: number
  low_stock_threshold: number
  location: string
  remark: string
  created_at: string
  updated_at: string
  photos: MaterialPhoto[]
}

export interface MaterialListItem {
  id: number
  code: string
  name: string
  model: string
  category: string
  specification: string
  stock_quantity: number
  low_stock_threshold: number
  location: string
  remark: string
  primary_photo_url: string | null
  photo_count: number
  is_low_stock: boolean
  created_at: string
}

export interface PaginatedMaterials {
  items: MaterialListItem[]
  total: number
  page: number
  page_size: number
}

export interface CompareResultItem {
  material: Material
  photo_url: string
  score: number
}

export interface CompareResponse {
  uploaded_url: string
  results: CompareResultItem[]
  total_compared: number
}

export interface CompareLogItem {
  id: number
  uploaded_filename: string
  uploaded_url: string
  matched_material: MaterialListItem | null
  score: number
  created_at: string
}

export interface CategoryCount {
  category: string
  count: number
}

export interface Stats {
  total_materials: number
  total_photos: number
  low_stock_count: number
  today_compare_count: number
  category_distribution: CategoryCount[]
  low_stock_materials: MaterialListItem[]
  recent_compares: CompareLogItem[]
}

export interface MaterialForm {
  code: string
  name: string
  model: string
  category: string
  specification: string
  stock_quantity: number
  low_stock_threshold: number
  location: string
  remark: string
}
