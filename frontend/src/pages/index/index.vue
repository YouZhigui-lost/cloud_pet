<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import { request } from '@/api/request'
import AppStatus from '@/components/AppStatus.vue'
import { useAuthStore } from '@/stores/auth'
import { usePetStore } from '@/stores/pet'

import type { HealthResult } from '@/types/models'

const auth = useAuthStore()
const petStore = usePetStore()

const healthStatus = ref<'loading' | 'ok' | 'error'>('loading')
const healthText = ref('正在连接服务…')
const creating = ref(false)
const formError = ref('')
const form = reactive({ name: '', species: 'dog' as 'cat' | 'dog' })

const stateItems = computed(() => {
  const state = petStore.currentPet?.state
  if (!state) {
    return []
  }
  return [
    { label: '饥饿', value: state.hunger },
    { label: '清洁', value: state.cleanliness },
    { label: '心情', value: state.mood },
    { label: '健康', value: state.health },
    { label: '亲密度', value: state.intimacy },
  ]
})

async function checkHealth(): Promise<void> {
  healthStatus.value = 'loading'
  healthText.value = '正在连接服务…'
  try {
    const data = await request<HealthResult>({ url: '/health', auth: false })
    healthStatus.value = 'ok'
    healthText.value = `服务正常 · ${data.version}`
  } catch {
    healthStatus.value = 'error'
    healthText.value = '连接失败，请检查服务是否已启动'
  }
}

async function submit(): Promise<void> {
  const name = form.name.trim()
  if (!name) {
    formError.value = '请给宠物起个名字'
    return
  }
  creating.value = true
  formError.value = ''
  try {
    await petStore.create({ name, species: form.species, appearance: { coat: 'default' } })
    form.name = ''
  } catch (cause) {
    formError.value = cause instanceof Error ? cause.message : '创建失败'
  } finally {
    creating.value = false
  }
}

onShow(() => {
  void checkHealth()
  void petStore.fetchPets()
})
</script>

<template>
  <view class="page">
    <view class="card header">
      <text class="title">宠物房间</text>
      <AppStatus :status="healthStatus" :text="healthText" />
      <text class="muted"
        >账号 #{{ auth.user?.id ?? '-' }} · 萌币 {{ auth.user?.coin_balance ?? 0 }}</text
      >
    </view>

    <view v-if="petStore.currentPet" class="card">
      <text class="pet-name">{{ petStore.currentPet.name }}</text>
      <text class="muted">
        {{ petStore.currentPet.species === 'dog' ? '小狗' : '小猫' }} · 当前宠物
      </text>
      <view class="stats">
        <view v-for="item in stateItems" :key="item.label" class="stat">
          <text class="stat__label">{{ item.label }}</text>
          <text class="stat__value">{{ item.value }}</text>
        </view>
      </view>
    </view>

    <view v-else class="card empty">
      <text class="empty__title">还没有宠物</text>
      <text class="muted">填写名字并选择种类，带它回家（链路演示）</text>

      <input v-model="form.name" class="input" placeholder="宠物名字" maxlength="20" />
      <view class="row species">
        <button
          class="button-ghost species__button"
          :class="{ 'species__button--active': form.species === 'dog' }"
          @click="form.species = 'dog'"
        >
          小狗
        </button>
        <button
          class="button-ghost species__button"
          :class="{ 'species__button--active': form.species === 'cat' }"
          @click="form.species = 'cat'"
        >
          小猫
        </button>
      </view>
      <button class="button-primary submit" :disabled="creating" @click="submit">带它回家</button>
      <text v-if="formError || petStore.error" class="error-text">
        {{ formError || petStore.error }}
      </text>
    </view>
  </view>
</template>

<style scoped lang="scss">
.header {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.title {
  font-size: 44rpx;
  font-weight: 700;
}

.pet-name {
  font-size: $font-lg;
  font-weight: 700;
}

.stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16rpx;
  margin-top: 24rpx;
}

.stat {
  background: $color-primary-soft;
  border-radius: $radius-md;
  padding: 16rpx;
  text-align: center;

  &__label {
    display: block;
    color: $color-muted;
    font-size: $font-sm;
  }

  &__value {
    display: block;
    font-weight: 700;
    font-size: $font-lg;
  }
}

.empty {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.empty__title {
  font-size: $font-lg;
  font-weight: 700;
}

.input {
  background: #fff;
  border: 2rpx solid #eadbd0;
  border-radius: $radius-md;
  padding: 16rpx;
}

.species__button--active {
  background: $color-primary;
  color: #fff;
}

.submit {
  margin-top: 8rpx;
}

.error-text {
  color: $color-danger;
  font-size: $font-sm;
}
</style>
