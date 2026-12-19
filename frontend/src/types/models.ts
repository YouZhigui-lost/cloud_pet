/** 与后端 `app/schemas/` 同名字段的领域类型。 */

export interface User {
  id: number
  nickname: string | null
  is_guest: boolean
  status: string
  current_pet_id: number | null
  coin_balance: number
  created_at: string
}

export interface PetState {
  hunger: number
  cleanliness: number
  mood: number
  health: number
  intimacy: number
  settled_at: string
  vaccine_protected_until: string | null
}

export interface Pet {
  id: number
  owner_user_id: number
  name: string
  species: string
  gender: string
  birthday: string | null
  appearance: Record<string, string>
  worn_items: Record<string, string>
  appearance_kind: string
  state: PetState | null
  is_current: boolean
  created_at: string
}

export interface PetListItem {
  id: number
  name: string
  species: string
  appearance: Record<string, string>
  is_current: boolean
}

export interface AuthResult {
  token: string
  expires_at: string
  user: User
}

export interface HealthResult {
  status: string
  database: string
  version: string
  env: string
}
