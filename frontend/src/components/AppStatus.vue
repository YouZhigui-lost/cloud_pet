<script setup lang="ts">
withDefaults(
  defineProps<{
    status?: 'idle' | 'loading' | 'ok' | 'error'
    text?: string
  }>(),
  {
    status: 'idle',
    text: '',
  },
)
</script>

<template>
  <view class="status" :class="`status--${status}`">
    <text class="status__dot" />
    <text class="status__text">{{ text }}</text>
  </view>
</template>

<style scoped lang="scss">
.status {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  background: #fff;
  font-size: 24rpx;

  &__dot {
    width: 14rpx;
    height: 14rpx;
    border-radius: 50%;
    background: #c9b8ad;
  }

  &__text {
    color: #8b6f60;
  }

  &--ok &__dot {
    background: #4caf7d;
  }

  &--loading &__dot {
    background: #f2a93b;
  }

  &--error &__dot {
    background: #d9534f;
  }
}
</style>
