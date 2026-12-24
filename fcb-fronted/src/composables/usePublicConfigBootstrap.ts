import { ConfigService } from '@/services'
import { TIME_CONSTANTS } from '@/constants'
import { useAlertStore } from '@/stores/alertStore'
import { useConfigStore } from '@/stores/configStore'

export function usePublicConfigBootstrap() {
  const alertStore = useAlertStore()
  const configStore = useConfigStore()

  const syncPublicConfig = async () => {
    const res = await ConfigService.getUserConfig()

    if (res.code !== 200 || !res.detail) {
      return
    }

    configStore.applyPublicMeta(res.detail.meta)
    const notice = configStore.applyRemoteConfig(res.detail.config)
    if (notice) {
      alertStore.showAlert(notice.message, 'success', TIME_CONSTANTS.ALERT_DURATION, {
        html: notice.html
      })
    }
  }

  return {
    syncPublicConfig
  }
}
