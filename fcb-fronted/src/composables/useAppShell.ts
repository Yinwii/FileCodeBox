import { computed, onMounted, onUnmounted, provide } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { AUTH_EVENTS } from '@/services'
import { ROUTES } from '@/constants'
import { useTheme } from './useTheme'
import { usePublicConfigBootstrap } from './usePublicConfigBootstrap'
import { useRouteLoading } from './useRouteLoading'
import { useAdminStore } from '@/stores/adminStore'

export function useAppShell() {
  const route = useRoute()
  const router = useRouter()
  const {
    isDarkMode,
    themeMode,
    themeSkin,
    setThemeMode,
    setThemeSkin,
    toggleTheme,
    initTheme,
    applyDefaultTheme
  } = useTheme()
  const { isLoading, setupRouteLoading } = useRouteLoading(router)
  const { syncPublicConfig } = usePublicConfigBootstrap()
  const adminStore = useAdminStore()
  const showGlobalControls = computed(() => route.meta.showGlobalControls !== false)
  const routeTransitionName = computed(() => String(route.meta.routeTransition || 'fade'))
  // 统一的 out-in 过渡：避免寄件/取件切换时两屏同时存在引起抖动与闪屏
  const routeTransitionMode = computed(() => 'out-in' as const)
  // 寄件/取件共用同一个外壳 key，避免切换时整页重挂载造成抖动与闪屏
  const routeViewKey = computed(() => {
    if (route.path === ROUTES.ADMIN || route.path.startsWith(`${ROUTES.ADMIN}/`)) {
      return ROUTES.ADMIN
    }
    if (route.path === ROUTES.HOME || route.path === ROUTES.SEND) {
      return 'public-transfer'
    }
    return route.fullPath
  })

  let cleanupThemeListener: (() => void) | null = null
  let setupRedirecting = false

  const handleUnauthorized = () => {
    adminStore.logout()
    if (router.currentRoute.value.path !== ROUTES.LOGIN) {
      void router.push({
        path: ROUTES.LOGIN,
        query: {
          redirect: router.currentRoute.value.fullPath
        }
      })
    }
  }

  const handleSetupRequired = (event: Event) => {
    const setupPath =
      event instanceof CustomEvent && typeof event.detail?.setupPath === 'string'
        ? event.detail.setupPath
        : '/setup'

    if (
      !setupPath ||
      setupRedirecting ||
      window.location.pathname.replace(/\/+$/, '') === setupPath
    ) {
      return
    }

    setupRedirecting = true
    window.location.assign(setupPath)
  }

  onMounted(async () => {
    setupRouteLoading()
    window.addEventListener(AUTH_EVENTS.UNAUTHORIZED, handleUnauthorized)
    window.addEventListener(AUTH_EVENTS.SETUP_REQUIRED, handleSetupRequired)
    try {
      await syncPublicConfig()
    } catch {
      // 配置接口不可用时回退到本地缓存配置
    }
    cleanupThemeListener = initTheme()
  })

  onUnmounted(() => {
    cleanupThemeListener?.()
    window.removeEventListener(AUTH_EVENTS.UNAUTHORIZED, handleUnauthorized)
    window.removeEventListener(AUTH_EVENTS.SETUP_REQUIRED, handleSetupRequired)
  })

  provide('isDarkMode', isDarkMode)
  provide('themeMode', themeMode)
  provide('themeSkin', themeSkin)
  provide('setThemeMode', setThemeMode)
  provide('setThemeSkin', setThemeSkin)
  provide('applyDefaultTheme', applyDefaultTheme)
  provide('toggleTheme', toggleTheme)
  provide('isLoading', isLoading)

  return {
    isDarkMode,
    themeMode,
    themeSkin,
    setThemeMode,
    setThemeSkin,
    isLoading,
    route,
    routeTransitionMode,
    routeTransitionName,
    routeViewKey,
    showGlobalControls
  }
}
