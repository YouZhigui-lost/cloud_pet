<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import AppStatus from '@/components/AppStatus.vue'
import { useAuthStore } from '@/stores/auth'
import { usePetStore } from '@/stores/pet'

const auth = useAuthStore()
const petStore = usePetStore()
const actionError = ref('')

const user = computed(() => auth.user)

async function switchTo(petId: number): Promise<void> {
  actionError.value = ''
  try {
    await petStore.switchCurrent(petId)
  } catch (cause) {
    actionError.value = cause instanceof Error ? cause.message : '切换失败'
  }
}

async function logout(): Promise<void> {
  await auth.logout()
  await auth.ensureGuest()
  await petStore.fetchPets()
}

function goHome(): void {
  uni.switchTab({ url: '/pages/index/index' })
}

onShow(() => {
  void petStore.fetchPets()
})
</script>

<template>
  <view class="page">
    <view class="card">
      <text class="title">我的</text>
      <AppStatus
        :status="petStore.loading ? 'loading' : 'idle'"
        :text="petStore.loading ? '正在读取…' : '账号信息'"
      />
      <text class="muted">账号 #{{ user?.id ?? '-' }}</text>
      <text class="muted">{{ user?.is_guest ? '游客（数据保存在本机浏览器）' : '正式账号' }}</text>
      <text class="muted">萌币余额 {{ user?.coin_balance ?? 0 }}</text>
    </view>

    <view class="card">
      <text class="section-title">我的宠物</text>
      <view v-if="petStore.pets.length === 0" class="muted">还没有宠物</view>
      <view v-for="pet in petStore.pets" :key="pet.id" class="pet-row">
        <view class="pet-meta">
          <text class="pet-name">{{ pet.name }}</text>
          <text class="muted">{{ pet.species === 'dog' ? '小狗' : '小猫' }}</text>
        </view>
        <button v-if="pet.is_current" class="button-ghost small" disabled>当前宠物</button>
        <button v-else class="button-primary small" @click="switchTo(pet.id)">设为当前</button>
      </view>
      <text v-if="actionError || petStore.error" class="error-text">
        {{ actionError || petStore.error }}
      </text>
    </view>

    <view class="card actions">
      <button class="button-ghost" @click="goHome">回到宠物房间</button>
      <button class="button-ghost" @click="logout">退出登录</button>
    </view>
  </view>
</template>

<style scoped lang="scss">
.title,
.section-title {
  font-size: $font-lg;
  font-weight: 700;
}

.section-title {
  margin-bottom: 16rpx;
  display: block;
}

.pet-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16rpx 0;
  border-bottom: 2rpx solid #f2e6dc;
}

.pet-meta {
  display: flex;
  flex-direction: column;
}

.pet-name {
  font-size: $font-md;
  font-weight: 600;
}

.small {
  font-size: $font-sm;
  padding: 8rpx 20rpx;
}

.actions {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.error-text {
  color: $color-danger;
  font-size: $font-sm;
}
</style>
