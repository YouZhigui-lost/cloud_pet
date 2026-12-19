import { get, put } from '@/api/request'

import type { User } from '@/types/models'

/** 当前用户信息。 */
export function getMe(): Promise<User> {
  return get<User>('/users/me')
}

/** 切换当前宠物，返回新的 current_pet_id。 */
export function switchCurrentPet(petId: number): Promise<{ current_pet_id: number }> {
  return put<{ current_pet_id: number }>('/users/me/current-pet', { pet_id: petId })
}
