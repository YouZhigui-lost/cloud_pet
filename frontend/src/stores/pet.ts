import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import { createPet, getCurrentPet, listPets } from '@/api/modules/pets'
import { switchCurrentPet } from '@/api/modules/users'
import { ERROR_CODES } from '@/config/constants'

import type { CreatePetPayload } from '@/types/api'
import type { Pet, PetListItem } from '@/types/models'

function errorCode(error: unknown): number {
  if (error && typeof error === 'object' && 'code' in error) {
    return Number((error as { code: unknown }).code)
  }
  return -1
}

export const usePetStore = defineStore('pet', () => {
  const pets = ref<PetListItem[]>([])
  const currentPet = ref<Pet | null>(null)
  const loading = ref(false)
  const error = ref('')
  const hasPet = computed(() => pets.value.length > 0)

  async function fetchPets(): Promise<void> {
    loading.value = true
    error.value = ''
    try {
      pets.value = await listPets()
      await fetchCurrent()
    } catch (cause) {
      error.value = cause instanceof Error ? cause.message : '连接失败'
    } finally {
      loading.value = false
    }
  }

  async function fetchCurrent(): Promise<void> {
    try {
      currentPet.value = await getCurrentPet()
    } catch (cause) {
      if (errorCode(cause) === ERROR_CODES.noCurrentPet) {
        currentPet.value = null
        return
      }
      throw cause
    }
  }

  async function create(payload: CreatePetPayload): Promise<Pet> {
    const created = await createPet(payload)
    await fetchPets()
    return created
  }

  async function switchCurrent(petId: number): Promise<void> {
    await switchCurrentPet(petId)
    await fetchPets()
  }

  return {
    pets,
    currentPet,
    loading,
    error,
    hasPet,
    fetchPets,
    fetchCurrent,
    create,
    switchCurrent,
  }
})
