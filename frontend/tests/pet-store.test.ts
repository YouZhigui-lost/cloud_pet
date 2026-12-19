import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { createPet, getCurrentPet, listPets } from '@/api/modules/pets'
import { switchCurrentPet } from '@/api/modules/users'
import { ERROR_CODES } from '@/config/constants'
import { usePetStore } from '@/stores/pet'

import type { Pet, PetListItem } from '@/types/models'

vi.mock('@/api/modules/pets', () => ({
  listPets: vi.fn(),
  getCurrentPet: vi.fn(),
  createPet: vi.fn(),
}))

vi.mock('@/api/modules/users', () => ({
  switchCurrentPet: vi.fn(),
}))

const listPetsMock = vi.mocked(listPets)
const getCurrentPetMock = vi.mocked(getCurrentPet)
const createPetMock = vi.mocked(createPet)
const switchCurrentPetMock = vi.mocked(switchCurrentPet)

const listItem: PetListItem = {
  id: 1,
  name: '豆豆',
  species: 'dog',
  appearance: { coat: 'gold' },
  is_current: true,
}

const pet: Pet = {
  id: 1,
  owner_user_id: 10,
  name: '豆豆',
  species: 'dog',
  gender: 'female',
  birthday: null,
  appearance: { coat: 'gold' },
  worn_items: {},
  appearance_kind: 'manual',
  created_at: '2026-12-19T12:00:00Z',
  is_current: true,
  state: {
    hunger: 60,
    cleanliness: 80,
    mood: 80,
    health: 100,
    intimacy: 20,
    settled_at: '2026-12-19T12:00:00Z',
    vaccine_protected_until: null,
  },
}

beforeEach(() => {
  setActivePinia(createPinia())
  vi.clearAllMocks()
  listPetsMock.mockResolvedValue([listItem])
  getCurrentPetMock.mockResolvedValue(pet)
})

describe('pet store', () => {
  it('读取宠物列表与当前宠物', async () => {
    const store = usePetStore()
    await store.fetchPets()

    expect(store.pets).toEqual([listItem])
    expect(store.currentPet?.id).toBe(1)
    expect(store.hasPet).toBe(true)
    expect(store.loading).toBe(false)
    expect(store.error).toBe('')
  })

  it('无宠物时把 40401 当作空态而不是错误', async () => {
    listPetsMock.mockResolvedValue([])
    getCurrentPetMock.mockRejectedValue({ code: ERROR_CODES.noCurrentPet, message: '当前没有宠物' })

    const store = usePetStore()
    await store.fetchPets()

    expect(store.hasPet).toBe(false)
    expect(store.currentPet).toBeNull()
    expect(store.error).toBe('')
  })

  it('其他错误记录为页面可展示的错误文案', async () => {
    listPetsMock.mockRejectedValue(new Error('连接失败'))

    const store = usePetStore()
    await store.fetchPets()

    expect(store.error).toBe('连接失败')
    expect(store.loading).toBe(false)
  })

  it('创建与切换后重新读取列表', async () => {
    createPetMock.mockResolvedValue(pet)
    switchCurrentPetMock.mockResolvedValue({ current_pet_id: 1 })

    const store = usePetStore()
    const created = await store.create({ name: '豆豆', species: 'dog' })
    expect(created.id).toBe(1)
    expect(listPetsMock).toHaveBeenCalledTimes(1)

    await store.switchCurrent(1)
    expect(switchCurrentPetMock).toHaveBeenCalledWith(1)
    expect(listPetsMock).toHaveBeenCalledTimes(2)
  })
})
