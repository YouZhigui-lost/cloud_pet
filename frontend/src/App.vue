<script setup lang="ts">
import { onLaunch } from '@dcloudio/uni-app'

import { useAuthStore } from '@/stores/auth'
import { usePetStore } from '@/stores/pet'
import { logger } from '@/utils/logger'

async function bootstrap(): Promise<void> {
  try {
    const auth = useAuthStore()
    await auth.ensureGuest()
    const pets = usePetStore()
    await pets.fetchPets()
  } catch (error) {
    // 启动阶段网络异常只记录，页面会自行展示失败状态
    logger.warn('bootstrap failed', error)
  }
}

onLaunch(() => {
  void bootstrap()
})
</script>
