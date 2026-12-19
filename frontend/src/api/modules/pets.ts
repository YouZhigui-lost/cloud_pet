import { get, post } from '@/api/request'

import type { CreatePetPayload } from '@/types/api'
import type { Pet, PetListItem } from '@/types/models'

/** 当前用户的宠物列表（最多 2 条）。 */
export function listPets(): Promise<PetListItem[]> {
  return get<PetListItem[]>('/pets')
}

/** 当前宠物（含状态）；无宠物时后端返回 40401。 */
export function getCurrentPet(): Promise<Pet> {
  return get<Pet>('/pets/current')
}

/** 创建宠物（含初始状态）。 */
export function createPet(payload: CreatePetPayload): Promise<Pet> {
  return post<Pet>('/pets', payload)
}
