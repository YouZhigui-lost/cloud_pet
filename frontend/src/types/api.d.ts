/** 与后端 `app/core/response.py` 的统一响应保持一致。 */
export interface ApiResponse<T> {
  code: number
  message: string
  data: T | null
  request_id: string
}

export interface PageData<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

/** 创建宠物请求体。 */
export interface CreatePetPayload {
  name: string
  species: 'cat' | 'dog'
  gender?: 'male' | 'female'
  birthday?: string | null
  appearance?: Record<string, string>
}
