<template>
  <div class="clone-shell" :class="{ 'clone-shell-dark': isDarkMode }">
    <header class="clone-header">
      <div class="clone-header-in">
        <RouterLink to="/" class="clone-logo" :aria-label="t('clone.homeLabel')">
          <span class="clone-logo-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="3" width="7" height="7" rx="1.5" />
              <rect x="14" y="3" width="7" height="7" rx="1.5" />
              <rect x="3" y="14" width="7" height="7" rx="1.5" />
              <rect x="14" y="14" width="7" height="7" rx="1.5" />
            </svg>
          </span>
          <span class="clone-logo-text">{{ t('clone.brandPrefix') }}<span>{{ t('clone.brandSuffix') }}</span></span>
        </RouterLink>

        <div class="clone-global-controls">
          <RouterLink
            v-if="showAdminAddress"
            :to="ROUTES.ADMIN"
            class="clone-control-pill"
            :aria-label="adminEntryLabel"
            :title="adminEntryLabel"
          >
            <ShieldCheckIcon v-if="adminStore.isAuthenticated" class="h-4 w-4" />
            <LogInIcon v-else class="h-4 w-4" />
          </RouterLink>
          <LanguageSwitcher />
          <ThemeSwitcher
            :is-dark-mode="isDarkMode"
            :theme-mode="themeMode"
            :theme-skin="themeSkin"
            @update:theme-mode="setThemeMode"
            @update:theme-skin="setThemeSkin"
          />
        </div>
      </div>
    </header>

    <div class="clone-hero">
      <div class="clone-hero-in">
        <span class="clone-sticker clone-sticker-s1">{{ t('clone.hero.stickerEncrypt') }}</span>
        <span class="clone-sticker clone-sticker-s2">{{ t('clone.hero.stickerNoSignup') }}</span>
        <h1>{{ t('clone.hero.titleA') }}<em>{{ t('clone.hero.titleB') }}</em></h1>
        <p>{{ t('clone.hero.subtitle') }}</p>
      </div>
    </div>

    <main class="clone-main">
      <div class="clone-card">
        <div class="clone-tabs" role="tablist" :aria-label="t('clone.tabs.ariaLabel')">
          <button
            type="button"
            role="tab"
            :aria-selected="activeTab === 'send'"
            :class="{ active: activeTab === 'send' }"
            @click="switchTab('send')"
          >
            {{ t('clone.tabs.send') }}
          </button>
          <button
            type="button"
            role="tab"
            :aria-selected="activeTab === 'pick'"
            :class="{ active: activeTab === 'pick' }"
            @click="switchTab('pick')"
          >
            {{ t('clone.tabs.pick') }}
          </button>
        </div>

        <!-- 寄件面板 -->
        <section v-if="activeTab === 'send'" class="clone-panel" :aria-label="t('clone.sendPanel.ariaLabel')" @paste.prevent="handlePaste">
          <div class="clone-seg" role="tablist" :aria-label="t('clone.sendPanel.typeAriaLabel')">
            <button
              type="button"
              :class="{ active: sendType === 'file' }"
              @click="sendType = 'file'"
            >
              {{ t('clone.sendPanel.typeFile') }}
            </button>
            <button
              type="button"
              :class="{ active: sendType === 'text' }"
              @click="sendType = 'text'"
            >
              {{ t('clone.sendPanel.typeText') }}
            </button>
          </div>

          <div v-if="guestUploadBlocked" class="clone-blocked">
            <p class="clone-blocked-title">{{ t('send.messages.guestUploadBlockedTitle') }}</p>
            <p class="clone-blocked-desc">{{ t('send.messages.guestUploadBlockedDesc') }}</p>
            <button type="button" class="clone-btn clone-grey" @click="goLoginForUpload">
              {{ t('send.messages.guestUploadBlockedAction') }}
            </button>
          </div>

          <template v-else>
            <div v-if="sendType === 'file'">
              <div
                class="clone-drop"
                :class="{ over: isDragOver }"
                role="button"
                tabindex="0"
                @click="fileInputRef?.click()"
                @keydown.enter.prevent="fileInputRef?.click()"
                @keydown.space.prevent="fileInputRef?.click()"
                @dragenter.prevent="isDragOver = true"
                @dragover.prevent="isDragOver = true"
                @dragleave.prevent="isDragOver = false"
                @drop.prevent="onFileDrop"
              >
                <div v-if="!hasSelectedFile" id="dropHint">
                  <div class="clone-up-ic">
                    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M12 16V4m0 0l-4 4m4-4l4 4" />
                      <path d="M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3" />
                    </svg>
                  </div>
                  <span>{{ t('clone.sendPanel.dropHint') }}</span><br />
                  <span class="clone-size-hint">{{ uploadDescription }}</span>
                </div>
                <div v-else id="filePicked">
                  <div class="clone-fname">{{ pickedFileLabel }}</div>
                  <div class="clone-fmeta">{{ pickedFileMeta }}</div>
                  <span class="clone-rm" @click.stop="clearPickedFiles">{{ t('clone.sendPanel.remove') }}</span>
                </div>
              </div>
              <input
                ref="fileInputRef"
                type="file"
                multiple
                class="clone-hidden-input"
                :accept="acceptedTypes"
                @change="onFileInputChange"
              />
            </div>

            <textarea
              v-else
              id="text-content"
              v-model="textContent"
              class="clone-textarea"
              rows="6"
              :placeholder="t('clone.sendPanel.textPlaceholder')"
            ></textarea>

            <div class="clone-opts">
              <span>
                {{ t('clone.sendPanel.expiration') }}
                <ModernSelect
                  v-if="!burnAfterRead"
                  :model-value="expirationCombined"
                  :options="expirationChoices"
                  variant="clone"
                  :aria-label="t('clone.sendPanel.expiration')"
                  @update:model-value="setExpirationCombined"
                />
                <b v-else class="clone-exp-burn">{{ t('clone.sendPanel.burnFixed') }}</b>
              </span>
              <button type="button" class="clone-records-link" @click="toggleSendDrawer">
                {{ t('send.sendRecords') }}
              </button>
            </div>

            <CustomExpirationEditor
              v-if="!burnAfterRead && expirationMethod === 'custom'"
              v-model="expirationValue"
              variant="clone"
              class="clone-custom-exp"
            />

            <div class="clone-checks">
              <label class="clone-check" :title="t('clone.sendPanel.encryptTitle')">
                <input v-model="strongEncrypt" type="checkbox" :disabled="isSubmitting" />
                <span class="clone-check-box" aria-hidden="true"></span>
                <span class="clone-check-label">
                  {{ t('clone.sendPanel.encryptLabel') }}
                  <small>{{ t('clone.sendPanel.encryptDesc') }}</small>
                </span>
              </label>
              <label
                class="clone-check"
                :class="{ disabled: !burnAvailable }"
                :title="burnAvailable ? t('clone.sendPanel.burnTitle') : t('clone.sendPanel.burnUnavailable')"
              >
                <input
                  v-model="burnAfterRead"
                  type="checkbox"
                  :disabled="isSubmitting || !burnAvailable"
                />
                <span class="clone-check-box" aria-hidden="true"></span>
                <span class="clone-check-label">
                  {{ t('clone.sendPanel.burnLabel') }}
                  <small>{{ t('clone.sendPanel.burnDesc') }}</small>
                </span>
              </label>
            </div>
            <p v-if="sendOptionHint" class="clone-send-hint">{{ sendOptionHint }}</p>

            <div class="clone-cta-row">
              <button
                type="button"
                class="clone-btn clone-cta"
                :disabled="isSubmitting"
                @click="submitSend"
              >
                {{ isSubmitting ? t('send.submitting') : t('clone.sendPanel.submit') }}
              </button>
              <button type="button" class="clone-btn clone-grey" @click="resetSend">
                {{ t('clone.sendPanel.sendAnother') }}
              </button>
            </div>

            <div v-if="isSubmitting && uploadProgress > 0" class="clone-progress">
              <i :style="{ width: `${uploadProgress}%` }"></i>
            </div>
            <div v-if="isSubmitting && uploadProgress > 0" class="clone-msg">
              {{ t('clone.sendPanel.uploading', { progress: Math.round(uploadProgress) }) }}
            </div>

            <!-- 寄件成功结果（参考项目内联结果区） -->
            <div v-if="sendResult" class="clone-result">
              <div class="clone-ok-line">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round">
                  <circle cx="12" cy="12" r="10" stroke-width="2" />
                  <path d="M8 12.5l2.6 2.6L16 9.5" />
                </svg>
                <span>{{
                  sentEncrypted
                    ? t('clone.result.successEncrypted')
                    : t('clone.result.successNormal')
                }}</span>
              </div>

              <template v-if="!sentEncrypted">
                <div class="clone-code-cells">
                  <button
                    v-for="(char, index) in sendResult.retrieveCode.split('')"
                    :key="index"
                    type="button"
                    class="clone-code-cell"
                    :title="t('clone.result.codeCellTitle', { code: sendResult.retrieveCode })"
                    :aria-label="t('clone.result.codeCellAria', { code: sendResult.retrieveCode })"
                    @click="copySentRecordCode(sendResult)"
                  >
                    {{ char }}
                  </button>
                </div>
                <div class="clone-code-label">{{ t('clone.result.codeLabel') }}</div>
              </template>

              <div class="clone-field">
                <input :value="sendResultLink" readonly :aria-label="t('clone.result.linkAria')" @focus="selectInput" />
                <button type="button" @click="copyResultLink(sendResult)">{{ t('clone.result.copyLink') }}</button>
              </div>

              <p class="clone-note">
                {{ t('clone.result.expiration', { expiration: sendResult.expiration }) }}
                <template v-if="sentEncrypted">
                  {{ t('clone.result.noteEncryptedLink') }}
                </template>
                <template v-else>
                  {{ t('clone.result.noteNormalLink') }}
                </template>
              </p>
              <p class="clone-note">
                {{
                  sentEncrypted
                    ? t('clone.result.noteEncryptedKey')
                    : sentBurn
                      ? t('clone.result.noteBurn')
                      : t('clone.result.noteCode')
                }}
              </p>

              <div class="clone-result-extras">
                <div class="clone-qr-box">
                  <QRCode :value="sendResultQrValue" :size="128" level="M" />
                  <span>{{ t('clone.result.scanQr') }}</span>
                </div>
                <div class="clone-result-actions">
                  <button
                    v-if="!sentEncrypted"
                    type="button"
                    class="clone-btn clone-grey"
                    @click="copySentRecordCode(sendResult)"
                  >
                    {{ t('clone.result.copyCode') }}
                  </button>
                  <button
                    v-if="!sentEncrypted"
                    type="button"
                    class="clone-btn clone-grey"
                    @click="copySentRecordWgetCommand(sendResult)"
                  >
                    {{ t('clone.result.copyWget') }}
                  </button>
                  <button
                    v-if="sentEncrypted"
                    type="button"
                    class="clone-btn clone-grey"
                    @click="copyResultLink(sendResult)"
                  >
                    {{ t('clone.result.copyFullLink') }}
                  </button>
                </div>
              </div>

              <div style="margin-top: 14px">
                <button type="button" class="clone-btn clone-grey" @click="resetSend">{{ t('clone.sendPanel.sendAnother') }}</button>
              </div>
            </div>
          </template>
        </section>

        <!-- 取件面板 -->
        <section v-else class="clone-panel clone-panel-pick" :aria-label="t('clone.pickPanel.ariaLabel')">
          <div class="clone-pick-head">
            <h2>{{ t('clone.pickPanel.title') }}</h2>
            <p>{{ t('clone.pickPanel.desc') }}</p>
          </div>

          <form class="clone-otp" @submit.prevent="lookupCode">
            <input
              v-for="(_, index) in otpSlots"
              :key="index"
              :ref="(el) => setOtpRef(el, index)"
              :value="otpSlots[index]"
              type="text"
              inputmode="text"
              maxlength="1"
              autocomplete="one-time-code"
              autocapitalize="characters"
              spellcheck="false"
              :class="{ filled: !!otpSlots[index] }"
              :aria-label="t('clone.pickPanel.otpAria', { index: index + 1 })"
              @input="onOtpInput($event, index)"
              @keydown="onOtpKeyDown($event, index)"
              @paste.stop.prevent="onOtpPaste($event, index)"
            />
          </form>

          <div class="clone-cta-row clone-pick-actions">
            <button
              type="button"
              class="clone-btn clone-cta"
              :disabled="isLookingUp"
              @click="lookupCode"
            >
              {{ isLookingUp ? t('common.loading') : t('clone.pickPanel.submit') }}
            </button>
            <button type="button" class="clone-btn clone-grey" @click="resetPick">{{ t('clone.pickPanel.reset') }}</button>
          </div>

          <div v-if="pickInfoLine" class="clone-info-line" v-html="pickInfoLine"></div>
          <div v-if="pickMessage" class="clone-msg" :class="pickMessageType">
            {{ pickMessage }}
          </div>

          <template v-if="pickResult">
            <template v-if="pickResult.content">
              <div v-if="displayPickContent" class="clone-text-out-wrap">
                <textarea id="textOut" class="clone-textarea clone-text-out" rows="8" readonly :value="displayPickContent"></textarea>
                <div class="clone-text-out-btns">
                  <button type="button" class="clone-btn clone-grey" @click="copyTextOut">
                    {{ t('clone.pickPanel.copyText') }}
                  </button>
                </div>
              </div>
              <p v-else class="clone-enc-locked">
                {{ t('clone.pickPanel.encryptedTextLocked') }}
              </p>
            </template>

            <template v-else>
              <div class="clone-msg" :class="pickDecryptKey || !pickIsEncryptedFile ? 'ok' : 'err'">
                {{ pickReadyMsg }}
              </div>
              <div class="clone-file-row">
                <div class="clone-file-info">
                  <div class="clone-file-name">{{ pickDisplayFilename }}</div>
                  <div class="clone-file-size">
                    {{ pickResult.size }}
                    <span v-if="pickIsEncryptedFile" class="clone-enc-tag">{{ t('clone.pickPanel.encryptedFileTag') }}</span>
                  </div>
                </div>
                <button
                  type="button"
                  class="clone-btn download-btn"
                  @click="downloadPickFile"
                >
                  {{ t('clone.pickPanel.download') }}
                </button>
              </div>
              <button
                type="button"
                class="clone-btn clone-cta clone-block-btn"
                @click="downloadPickFile"
              >
                {{ t('clone.pickPanel.downloadAll') }}
              </button>
            </template>

            <p v-if="pickBurnNote" class="clone-burn-note">{{ pickBurnNote }}</p>

            <button
              type="button"
              class="clone-btn clone-grey clone-block-btn clone-reply-send"
              @click="switchTab('send')"
            >
              {{ t('clone.pickPanel.sendToo') }}
            </button>
            <p class="clone-note clone-pick-note">
              {{ t('clone.pickPanel.autoNote') }}
            </p>
          </template>
          <template v-else>
            <p class="clone-note clone-pick-note">
              {{ t('clone.pickPanel.autoNote') }}
            </p>
            <div class="clone-pick-tips">
              <b>{{ t('clone.pickPanel.tipsTitle') }}</b>
              <ul>
                <li>{{ t('clone.pickPanel.tip1') }}</li>
                <li>{{ t('clone.pickPanel.tip2') }}</li>
                <li>{{ t('clone.pickPanel.tip3') }}</li>
              </ul>
            </div>
          </template>
        </section>
      </div>

      <div class="clone-feats" :aria-label="t('clone.features.ariaLabel')">
        <article class="clone-feat clone-feat-1">
          <div class="clone-fi">
            <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 3l7 3v5c0 4.5-3 8.5-7 10-4-1.5-7-5.5-7-10V6z" />
              <rect x="9.2" y="11" width="5.6" height="4.6" rx="1" />
              <path d="M10.6 11V9.6a1.4 1.4 0 0 1 2.8 0V11" />
            </svg>
          </div>
          <b>{{ t('clone.features.encryptTitle') }}</b><span>{{ t('clone.features.encryptText') }}</span>
        </article>
        <article class="clone-feat clone-feat-2">
          <div class="clone-fi">
            <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="1.9" stroke-linecap="round">
              <circle cx="12" cy="12" r="9" />
              <path d="M12 7v5l3 3" />
            </svg>
          </div>
          <b>{{ t('clone.features.expireTitle') }}</b><span>{{ t('clone.features.expireText') }}</span>
        </article>
        <article class="clone-feat clone-feat-3">
          <div class="clone-fi">
            <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="1.9" stroke-linecap="round">
              <circle cx="12" cy="8" r="4" />
              <path d="M4.5 20.5c1.4-3.4 4.2-5 7.5-5s6.1 1.6 7.5 5" />
            </svg>
          </div>
          <b>{{ t('clone.features.noSignupTitle') }}</b><span>{{ t('clone.features.noSignupText') }}</span>
        </article>
      </div>
    </main>

    <footer class="clone-footer">
      <div class="clone-footer-in">
        <span>{{ t('clone.footer.brand') }}</span>
        <button type="button" class="clone-footer-link" @click="toggleSendDrawer">
          {{ t('clone.footer.records') }}
        </button>
        <span>{{ t('clone.footer.slogan') }}</span>
      </div>
    </footer>

    <SideDrawer :visible="showDrawer" :title="t('send.sendRecords')" @close="toggleSendDrawer">
      <SentRecordList
        :records="sendRecords"
        @copy-link="copyRecordLink"
        @view-details="viewSentDetails"
        @delete-record="deleteSentRecord"
      />
    </SideDrawer>
  </div>
</template>

<script setup lang="ts">
import { computed, inject, nextTick, onMounted, ref, watch } from 'vue'
import type { Ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import QRCode from 'qrcode.vue'
import { LogInIcon, ShieldCheckIcon } from 'lucide-vue-next'
import LanguageSwitcher from '@/components/common/LanguageSwitcher.vue'
import ModernSelect from '@/components/common/ModernSelect.vue'
import CustomExpirationEditor from '@/components/common/CustomExpirationEditor.vue'
import ThemeSwitcher from '@/components/common/ThemeSwitcher.vue'
import SideDrawer from '@/components/common/SideDrawer.vue'
import SentRecordList from '@/components/common/SentRecordList.vue'
import { useRetrieveFlow, useSendFlow } from '@/composables'
import { ROUTES, THEME_MODES, THEME_SKINS } from '@/constants'
import { useAdminStore } from '@/stores/adminStore'
import { useConfigStore } from '@/stores/configStore'
import { copyToClipboard } from '@/utils/clipboard'
import {
  buildEncryptedShareLink,
  decryptBytes,
  decryptText,
  generateEncryptKey,
  isEncryptedFileName,
  isEncryptedText,
  readEncryptKey,
  readKeyFromHashQuery,
  rememberEncryptKey,
  stripEncryptedFileSuffix
} from '@/utils/clone-crypto'
import { useAlertStore } from '@/stores/alertStore'
import { buildDownloadUrl, buildRetrieveUrl } from '@/utils/share-url'
import { isExpirationWithinLimit } from '@/utils/send-record'
import { getStorageUnit } from '@/utils/convert'
import { getErrorMessage } from '@/utils/common'
import type {
  SentFileRecord,
  ShareMetadataResponse,
  ThemeMode,
  ThemeSkin
} from '@/types'

const { t, locale } = useI18n()
const route = useRoute()
const router = useRouter()
const isDarkMode = inject<Ref<boolean>>('isDarkMode', ref(false))
const themeMode = inject<Ref<ThemeMode>>('themeMode', ref(THEME_MODES.SYSTEM))
const themeSkin = inject<Ref<ThemeSkin>>('themeSkin', ref(THEME_SKINS.DEFAULT))
const setThemeMode = inject<(mode: ThemeMode) => void>('setThemeMode', () => {})
const setThemeSkin = inject<(skin: ThemeSkin) => void>('setThemeSkin', () => {})
const configStore = useConfigStore()
const adminStore = useAdminStore()
const alertStore = useAlertStore()
const showAdminAddress = computed(() => configStore.config.show_admin_addr === 1)
const adminEntryLabel = computed(() =>
  t(adminStore.isAuthenticated ? 'admin.session.loggedIn' : 'admin.session.loggedOut')
)

const activeTab = computed<'send' | 'pick'>(() =>
  route.path === ROUTES.SEND ? 'send' : 'pick'
)
const switchTab = (tab: 'send' | 'pick') => {
  const target = tab === 'send' ? ROUTES.SEND : ROUTES.HOME
  if (route.path !== target) void router.push(target)
}
const goLoginForUpload = () => {
  void router.push({ path: ROUTES.LOGIN, query: { redirect: ROUTES.SEND } })
}

// 寄件逻辑复用 useSendFlow，保持上传、分片、有效期、记录能力完全一致
const {
  guestUploadBlocked,
  sendType,
  selectedFile,
  selectedFiles,
  textContent,
  expirationMethod,
  expirationValue,
  uploadProgress,
  acceptedTypes,
  showDrawer,
  selectedRecord: sendResult,
  isSubmitting,
  sendRecords,
  uploadDescription,
  closeDetails,
  copySentRecordCode,
  copySentRecordLink,
  copySentRecordWgetCommand,
  getQRCodeValue,
  handleFileDrop: flowHandleFileDrop,
  handleFileSelected,
  handleFilesSelected,
  handlePaste,
  handleSubmit,
  toggleDrawer,
  viewDetails,
  deleteRecord: deleteSentRecord
} = useSendFlow()

const fileInputRef = ref<HTMLInputElement | null>(null)
const isDragOver = ref(false)
const hasSelectedFile = computed(
  () => Boolean(selectedFile.value) || selectedFiles.value.length > 0
)
const pickedFileLabel = computed(() => {
  if (selectedFile.value) return selectedFile.value.name
  const files = selectedFiles.value
  if (files.length === 1) return files[0].name
  return t('clone.sendPanel.multiFiles', {
    count: files.length,
    name: files[0]?.name ?? ''
  })
})
const pickedFileMeta = computed(() => {
  if (selectedFile.value) return getStorageUnit(selectedFile.value.size)
  const total = selectedFiles.value.reduce((sum, file) => sum + file.size, 0)
  return t('clone.sendPanel.multiFilesMeta', {
    count: selectedFiles.value.length,
    size: getStorageUnit(total)
  })
})
const clearPickedFiles = () => {
  selectedFile.value = null
  selectedFiles.value = []
  if (fileInputRef.value) fileInputRef.value.value = ''
}
const onFileInputChange = async (event: Event) => {
  const input = event.target as HTMLInputElement
  const files = Array.from(input.files ?? [])
  if (files.length === 0) return
  if (files.length === 1) await handleFileSelected(files[0])
  else await handleFilesSelected(files)
}
const onFileDrop = async (event: DragEvent) => {
  isDragOver.value = false
  await flowHandleFileDrop(event)
}

const expirationChoices = computed(() => {
  const config = configStore.config
  const options: Array<{ value: string; label: string }> = []
  const valueSets: Record<string, number[]> = {
    minute: [10, 30, 60],
    hour: [1, 6, 12],
    day: [1, 3, 7, 30],
    week: [1, 2],
    month: [1, 3, 6],
    year: [1],
    count: [1, 5, 10],
    forever: [1]
  }
  for (const method of config.expire_style) {
    if (method === 'custom') {
      options.push({ value: 'custom', label: t('send.expiration.units.custom') })
      continue
    }
    const values = valueSets[method] ?? [1]
    for (const value of values) {
      if (!isExpirationWithinLimit(method, String(value), config.max_save_seconds || 0)) continue
      const display =
        method === 'forever'
          ? t('clone.sendPanel.forever')
          : `${value} ${getUnit(method, value)}`
      options.push({ value: `${method}:${value}`, label: display })
    }
  }
  return options.length > 0
    ? options
    : [
        {
          value: `${expirationMethod.value}:${expirationValue.value}`,
          label: `${expirationValue.value} ${getUnit(expirationMethod.value, expirationValue.value)}`
        }
      ]
})
const getUnit = (method: string, amount?: string | number) => {
  const single = amount != null && amount !== '' && Number(amount) === 1
  switch (method) {
    case 'minute':
      return t(single ? 'clone.sendPanel.units.minute' : 'clone.sendPanel.units.minutes')
    case 'hour':
      return t(single ? 'clone.sendPanel.units.hour' : 'clone.sendPanel.units.hours')
    case 'day':
      return t(single ? 'clone.sendPanel.units.day' : 'clone.sendPanel.units.days')
    case 'week':
      return t(single ? 'clone.sendPanel.units.week' : 'clone.sendPanel.units.weeks')
    case 'month':
      return t(single ? 'clone.sendPanel.units.month' : 'clone.sendPanel.units.months')
    case 'year':
      return t(single ? 'clone.sendPanel.units.year' : 'clone.sendPanel.units.years')
    case 'count':
      return t(single ? 'clone.sendPanel.units.time' : 'clone.sendPanel.units.times')
    default:
      return ''
  }
}
const expirationCombined = computed({
  get: () =>
    expirationMethod.value === 'custom'
      ? 'custom'
      : `${expirationMethod.value}:${expirationValue.value}`,
  set: (value: string) => {
    if (value === 'custom') {
      expirationMethod.value = 'custom'
      if (
        !expirationValue.value.trim() ||
        /^\d+$/.test(expirationValue.value.trim())
      ) {
        expirationValue.value = t('send.expiration.customEditor.defaultText')
      }
      return
    }
    const [method, amount] = value.split(':')
    expirationMethod.value = method
    expirationValue.value = amount
  }
})
const setExpirationCombined = (value: string | number) => {
  expirationCombined.value = String(value)
}
watch(
  expirationChoices,
  (choices) => {
    if (!choices.some((choice) => choice.value === expirationCombined.value)) {
      expirationCombined.value = choices[0].value
    }
  },
  { immediate: true }
)

const strongEncrypt = ref(false)
const burnAfterRead = ref(false)
const burnAvailable = computed(() => configStore.config.expire_style.includes('count'))
watch(burnAvailable, (available) => {
  if (!available) burnAfterRead.value = false
})
const sendOptionHint = computed(() => {
  if (strongEncrypt.value && burnAfterRead.value) {
    return t('clone.sendPanel.hintBoth')
  }
  if (strongEncrypt.value) {
    return t('clone.sendPanel.hintEncrypt')
  }
  if (burnAfterRead.value) {
    return t('clone.sendPanel.hintBurn')
  }
  return ''
})
const sentMeta = ref<{ code: string; key: string; burn: boolean } | null>(null)
const sentEncrypted = computed(() => Boolean(sentMeta.value?.key))
const sentBurn = computed(() => Boolean(sentMeta.value?.burn))

const submitSend = async () => {
  if (isSubmitting.value) return
  const strong = strongEncrypt.value
  const burn = burnAfterRead.value && burnAvailable.value
  const key = strong ? generateEncryptKey() : ''
  await handleSubmit({
    encryptKey: key || undefined,
    expireStyle: burn ? 'count' : undefined,
    expireValue: burn ? 1 : undefined
  })
  if (sendResult.value) {
    const code = sendResult.value.retrieveCode
    if (key) rememberEncryptKey(code, key)
    sentMeta.value = { code, key, burn }
    await nextTick()
    document.querySelector('.clone-result')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
  }
}
const resetSend = () => {
  closeDetails()
  sentMeta.value = null
  selectedFile.value = null
  selectedFiles.value = []
  textContent.value = ''
  strongEncrypt.value = false
  burnAfterRead.value = false
  if (fileInputRef.value) fileInputRef.value.value = ''
}
const toggleSendDrawer = () => toggleDrawer()
const viewSentDetails = (record: Parameters<typeof viewDetails>[0]) => {
  viewDetails(record)
}
const sendResultLink = computed(() => {
  if (!sendResult.value) return ''
  const code = sendResult.value.retrieveCode
  if (sentMeta.value && sentMeta.value.key && sentMeta.value.code === code) {
    return buildEncryptedShareLink(code, sentMeta.value.key)
  }
  return buildRetrieveUrl(code)
})
const sendResultQrValue = computed(() =>
  sendResult.value && !sentEncrypted.value
    ? getQRCodeValue(sendResult.value)
    : sendResultLink.value
)
const copyResultLink = async (record: SentFileRecord) => {
  if (sentMeta.value && sentMeta.value.key && sentMeta.value.code === record.retrieveCode) {
    await copyToClipboard(sendResultLink.value, {
      successMsg: t('clone.copy.linkCopied'),
      errorMsg: t('clone.copy.linkFailed'),
      notify: (message, kind) => alertStore.showAlert(message, kind)
    })
    return
  }
  await copySentRecordLink(record)
}
const copyRecordLink = async (record: SentFileRecord) => {
  const key = readEncryptKey(record.retrieveCode)
  if (key) {
    await copyToClipboard(buildEncryptedShareLink(record.retrieveCode, key), {
      successMsg: t('clone.copy.encryptedLinkCopied'),
      errorMsg: t('clone.copy.linkFailed'),
      notify: (message, kind) => alertStore.showAlert(message, kind)
    })
    return
  }
  await copySentRecordLink(record)
}
const selectInput = (event: Event) => {
  const target = event.target
  if (target instanceof HTMLInputElement) target.select()
}

// 取件逻辑复用 useRetrieveFlow，保持查询、下载、文字预览完全一致
const {
  code,
  inspectedFile,
  error: retrieveError,
  inputStatus,
  selectedRecord: pickResult,
  closeDetails: closePickDetails,
  copyContent,
  inspectCode,
  resetInspection,
  handleSubmit: flowHandleSubmit
} = useRetrieveFlow()

const otpSlots = ref<string[]>(Array(5).fill(''))
const otpRefs = ref<HTMLInputElement[]>([])
const isLookingUp = ref(false)
const pickMessage = ref('')
const pickMessageType = ref<'' | 'ok' | 'err'>('')
const pickMeta = ref<ShareMetadataResponse | null>(null)
const pickDecryptKey = ref('')
const decryptedText = ref('')
const joinedOtp = computed(() => otpSlots.value.join(''))
const pickDownloadUrl = computed(() =>
  pickResult.value ? buildDownloadUrl(pickResult.value.downloadUrl) : ''
)
const displayPickContent = computed(() => {
  if (!pickResult.value?.content) return ''
  if (isEncryptedText(pickResult.value.content)) return decryptedText.value
  return pickResult.value.content
})
const pickIsEncryptedFile = computed(() =>
  Boolean(pickResult.value?.filename && isEncryptedFileName(pickResult.value.filename))
)
const pickDisplayFilename = computed(() =>
  pickResult.value ? stripEncryptedFileSuffix(pickResult.value.filename) : ''
)
const pickReadyMsg = computed(() => {
  if (!pickResult.value) return ''
  if (pickResult.value.downloadUrl) {
    if (pickIsEncryptedFile.value) {
      return pickDecryptKey.value
        ? t('clone.pickPanel.readyEncrypted')
        : t('clone.pickPanel.encryptedLocked')
    }
    return t('clone.pickPanel.ready')
  }
  return t('clone.pickPanel.fileReady')
})
const pickBurnNote = computed(() => {
  if (!pickResult.value || !pickMeta.value || pickMeta.value.expired_count !== 1) return ''
  if (pickResult.value.content) {
    return t('clone.pickPanel.burnNoteText')
  }
  return t('clone.pickPanel.burnNoteFile')
})
const pickInfoLine = computed(() => {
  const meta = pickMeta.value
  if (!meta) return ''
  const encryptedFile = Boolean(meta.name && isEncryptedFileName(meta.name))
  const typeLabel =
    meta.is_text || meta.type === 'text'
      ? t('clone.pickPanel.typeText')
      : encryptedFile
        ? t('clone.pickPanel.typeEncryptedFile')
        : t('clone.pickPanel.typeFile')
  const sizeLabel = getStorageUnit(meta.size)
  const dateLocale = locale.value === 'en-US' ? 'en-US' : 'zh-CN'
  const expireLabel =
    meta.expired_count != null && meta.expired_count >= 0
      ? meta.expired_count === 1
        ? t('clone.pickPanel.remainingOneBurn')
        : t('clone.pickPanel.remainingCount', { count: meta.expired_count })
      : meta.expired_at
        ? new Date(meta.expired_at).toLocaleString(dateLocale, { hour12: false })
        : t('clone.pickPanel.notSet')
  return t('clone.pickPanel.infoLine', {
    type: typeLabel,
    size: sizeLabel,
    expire: expireLabel
  })
})
const resolveDecryptKey = (targetCode: string) => {
  const queryKey = route.query.key
  if (typeof queryKey === 'string' && queryKey) return queryKey
  return readKeyFromHashQuery() || readEncryptKey(targetCode)
}

const setOtpRef = (el: unknown, index: number) => {
  if (el instanceof HTMLInputElement) otpRefs.value[index] = el
}
const focusOtp = async (index: number) => {
  await nextTick()
  otpRefs.value[Math.max(0, Math.min(index, otpSlots.value.length - 1))]?.focus()
}
const syncOtp = (value: string) => {
  const chars = value.toUpperCase().replace(/\s/g, '').slice(0, otpSlots.value.length).split('')
  otpSlots.value = Array.from({ length: otpSlots.value.length }, (_, index) => chars[index] ?? '')
}
const onOtpInput = (event: Event, index: number) => {
  const target = event.target as HTMLInputElement
  const value = target.value.toUpperCase()
  if (value.length > 1) {
    fillOtpFrom(value, index)
    return
  }
  otpSlots.value[index] = value.slice(-1)
  if (value && index < otpSlots.value.length - 1) void focusOtp(index + 1)
}
const fillOtpFrom = (value: string, startIndex: number) => {
  const chars = value.toUpperCase().replace(/\s/g, '').slice(0, otpSlots.value.length - startIndex).split('')
  if (chars.length === 0) return
  chars.forEach((char, offset) => {
    otpSlots.value[startIndex + offset] = char
  })
  void focusOtp(Math.min(startIndex + chars.length, otpSlots.value.length - 1))
}
const onOtpKeyDown = (event: KeyboardEvent, index: number) => {
  if (event.key === 'Backspace' && !otpSlots.value[index] && index > 0) {
    event.preventDefault()
    void focusOtp(index - 1)
  }
}
const onOtpPaste = (event: ClipboardEvent, index: number) => {
  fillOtpFrom(event.clipboardData?.getData('text') ?? '', index)
}
const resetPick = () => {
  syncOtp('')
  code.value = ''
  pickMessage.value = ''
  pickMessageType.value = ''
  pickMeta.value = null
  pickDecryptKey.value = ''
  decryptedText.value = ''
  resetInspection()
  closePickDetails()
  void focusOtp(0)
}
const lookupCode = async () => {
  if (isLookingUp.value || inputStatus.value.loading) return
  pickMessage.value = ''
  pickMessageType.value = ''
  pickMeta.value = null
  pickDecryptKey.value = ''
  decryptedText.value = ''
  closePickDetails()
  resetInspection()

  if (joinedOtp.value.length < otpSlots.value.length) {
    pickMessage.value = t('clone.pickPanel.codeShort', {
      count: otpSlots.value.length - joinedOtp.value.length
    })
    pickMessageType.value = 'err'
    void focusOtp(joinedOtp.value.length)
    return
  }

  isLookingUp.value = true
  const attemptCode = joinedOtp.value
  code.value = attemptCode
  try {
    await inspectCode()
    pickMeta.value = inspectedFile.value
    await flowHandleSubmit()
    if (pickResult.value) {
      const key = resolveDecryptKey(attemptCode)
      pickDecryptKey.value = key
      if (pickResult.value.content && isEncryptedText(pickResult.value.content)) {
        if (!key) {
          pickMessage.value = t('clone.pickPanel.encryptedLocked')
          pickMessageType.value = 'err'
        } else {
          try {
            decryptedText.value = decryptText(pickResult.value.content, key)
          } catch {
            pickMessage.value = t('clone.pickPanel.decryptFailed')
            pickMessageType.value = 'err'
          }
        }
      } else {
        decryptedText.value = pickResult.value.content ?? ''
      }
      await nextTick()
      document.querySelector('.clone-info-line, .clone-msg, .clone-file-row')?.scrollIntoView({
        behavior: 'smooth',
        block: 'nearest'
      })
    } else if (retrieveError.value) {
      pickMessage.value = retrieveError.value
      pickMessageType.value = 'err'
    }
  } catch (err: unknown) {
    pickMessage.value = getErrorMessage(err, t('retrieve.messages.unknownError'))
    pickMessageType.value = 'err'
  } finally {
    isLookingUp.value = false
  }
}
const copyTextOut = async () => {
  const content = displayPickContent.value
  if (!content) return
  await copyToClipboard(content, {
    successMsg: t('fileRecord.contentCopied'),
    errorMsg: t('fileRecord.copyFailed'),
    notify: (message, kind) => alertStore.showAlert(message, kind)
  })
}
const downloadPickFile = async () => {
  const result = pickResult.value
  const url = pickDownloadUrl.value
  if (!result || !url) return

  if (pickIsEncryptedFile.value) {
    const key = pickDecryptKey.value || resolveDecryptKey(result.code)
    if (!key) {
      pickMessage.value = t('clone.pickPanel.encryptedLocked')
      pickMessageType.value = 'err'
      return
    }
    pickDecryptKey.value = key
    try {
      const response = await fetch(url)
      if (!response.ok) throw new Error(t('clone.pickPanel.downloadFailed', { status: response.status }))
      const payload = new Uint8Array(await response.arrayBuffer())
      const plain = decryptBytes(payload, key)
      const blob = new Blob([
        plain.buffer.slice(plain.byteOffset, plain.byteOffset + plain.byteLength) as ArrayBuffer
      ])
      const objectUrl = URL.createObjectURL(blob)
      const anchor = document.createElement('a')
      anchor.href = objectUrl
      anchor.download = pickDisplayFilename.value || 'download'
      document.body.appendChild(anchor)
      anchor.click()
      anchor.remove()
      setTimeout(() => URL.revokeObjectURL(objectUrl), 30_000)
      if (pickBurnNote.value) {
        pickMessage.value = t('clone.pickPanel.decryptedDownloaded')
        pickMessageType.value = 'ok'
      }
    } catch (err: unknown) {
      pickMessage.value = t('clone.pickPanel.decryptDownloadFailed', {
        reason: getErrorMessage(err, t('clone.pickPanel.checkKey'))
      })
      pickMessageType.value = 'err'
    }
    return
  }

  const anchor = document.createElement('a')
  anchor.href = url
  anchor.target = '_blank'
  anchor.rel = 'noopener noreferrer'
  anchor.download = result.filename ?? ''
  document.body.appendChild(anchor)
  anchor.click()
  anchor.remove()
}

watch(otpSlots, (slots) => {
  const next = slots.join('')
  if (next !== code.value && next.length < slots.length && pickMessageType.value === 'err') {
    pickMessage.value = ''
    pickMessageType.value = ''
  }
})

const applyRouteQuery = () => {
  const queryCode = route.query.code
  if (queryCode && typeof queryCode === 'string') {
    syncOtp(queryCode)
    if (joinedOtp.value.length === otpSlots.value.length) {
      void lookupCode()
    }
  } else if (activeTab.value === 'pick') {
    void focusOtp(0)
  }
}

onMounted(() => {
  applyRouteQuery()
})

watch(
  () => [route.query.code, route.query.key] as const,
  () => {
    if (route.query.code) applyRouteQuery()
  }
)
</script>

<style scoped>
/* 完整复刻参考站：文件快递柜视觉规范 */
.clone-shell {
  --clone-bg: #fffbf0;
  --clone-card: #ffffff;
  --clone-ink: #22252d;
  --clone-muted: #5b6472;
  --clone-subtle: #9aa3b2;
  --clone-pink: #ff6b9d;
  --clone-pink-hover: #ff578f;
  --clone-yellow: #ffd93d;
  --clone-cream: #fff3d6;
  --clone-mint: #2ec4b6;
  --clone-mint-soft: #d9f5f1;
  --clone-pink-soft: #ffe0ec;
  --clone-line: #e8e2d2;
  --clone-shadow: #22252d;
  min-height: 100vh;
  background: var(--clone-bg);
  color: var(--clone-ink);
  font-family: -apple-system, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  font-size: 14px;
  -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
}

.clone-shell-dark {
  --clone-bg: #1e1b17;
  --clone-card: #2a2621;
  --clone-ink: #fff8e7;
  --clone-muted: #d6cbb8;
  --clone-subtle: #a79b87;
  --clone-cream: #3d342a;
  --clone-line: #52473a;
  --clone-shadow: #000000;
  --clone-pink-soft: #573244;
  --clone-mint-soft: #264944;
}

.clone-header,
.clone-hero,
.clone-main,
.clone-footer {
  position: relative;
  z-index: 1;
}

.clone-header {
  z-index: 30;
}

.clone-header-in {
  max-width: 760px;
  margin: 0 auto;
  padding: 0 16px;
  height: 68px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.clone-logo {
  font-size: 19px;
  font-weight: 900;
  display: flex;
  align-items: center;
  color: var(--clone-ink);
  text-decoration: none;
  cursor: pointer;
}

.clone-logo-mark {
  display: grid;
  width: 40px;
  height: 40px;
  flex: none;
  place-items: center;
  margin-right: 11px;
  border: 2.5px solid var(--clone-shadow);
  border-radius: 11px;
  background: var(--clone-yellow);
  color: var(--clone-shadow);
  box-shadow: 3px 3px 0 var(--clone-shadow);
  transform: rotate(-3deg);
}

.clone-logo-text span {
  color: var(--clone-pink);
}

.clone-global-controls {
  display: flex;
  align-items: center;
  gap: 6px;
}

.clone-global-controls :deep(.theme-switcher-trigger),
.clone-global-controls :deep(button.rounded-full),
.clone-control-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 6px 12px;
  border: 2.5px solid var(--clone-shadow) !important;
  border-radius: 999px !important;
  background: var(--clone-card) !important;
  box-shadow: 3px 3px 0 var(--clone-shadow) !important;
  color: var(--clone-ink) !important;
  font-weight: 800;
  backdrop-filter: none !important;
  transition: transform 0.12s, box-shadow 0.12s, background 0.12s;
}

.clone-global-controls :deep(.theme-switcher-trigger) {
  padding: 6px 10px;
}

.clone-global-controls :deep(.theme-switcher-menu),
.clone-global-controls :deep(div.absolute.right-0) {
  z-index: 50;
  border: 2.5px solid var(--clone-shadow) !important;
  border-radius: 16px !important;
  background: var(--clone-card) !important;
  box-shadow: 4px 4px 0 var(--clone-shadow) !important;
  color: var(--clone-ink) !important;
}

.clone-control-pill {
  width: 44px;
  padding: 0;
}

.clone-hero-in {
  max-width: 760px;
  margin: 0 auto;
  padding: 34px 16px 8px;
  text-align: center;
  position: relative;
}

.clone-hero h1 {
  font-size: 42px;
  overflow-wrap: break-word;
  font-weight: 900;
  line-height: 1.25;
  color: var(--clone-ink);
}

.clone-hero h1 em {
  font-style: normal;
  background: var(--clone-yellow);
  border: 3px solid var(--clone-shadow);
  border-radius: 16px;
  padding: 1px 16px 4px;
  display: inline-block;
  transform: rotate(-1.5deg);
  box-shadow: 4px 4px 0 var(--clone-shadow);
  margin-left: 14px;
  color: var(--clone-shadow);
}

.clone-hero p {
  margin-top: 18px;
  color: var(--clone-muted);
  font-size: 15px;
  font-weight: 600;
  line-height: 1.7;
}

.clone-sticker {
  position: absolute;
  border: 2px solid var(--clone-shadow);
  border-radius: 999px;
  padding: 4px 13px;
  font-size: 12px;
  font-weight: 800;
  box-shadow: 2px 2px 0 var(--clone-shadow);
  z-index: 2;
}

.clone-sticker-s1 {
  left: 6%;
  top: 22px;
  background: var(--clone-pink);
  color: #fff;
  transform: rotate(-8deg);
}

.clone-sticker-s2 {
  right: 6%;
  top: 86px;
  background: var(--clone-card);
  color: var(--clone-ink);
  transform: rotate(6deg);
}

.clone-main {
  max-width: 760px;
  margin: 22px auto 28px;
  padding: 0 16px;
}

.clone-card {
  background: var(--clone-card);
  border: 3px solid var(--clone-shadow);
  border-radius: 26px;
  box-shadow: 7px 7px 0 var(--clone-shadow);
  overflow: hidden;
}

.clone-tabs {
  display: flex;
  background: var(--clone-cream);
  border: 2.5px solid var(--clone-shadow);
  margin: 20px 22px 0;
  padding: 4px;
  gap: 4px;
  border-radius: 999px;
}

.clone-tabs button {
  flex: 1;
  text-align: center;
  padding: 11px 0;
  border-radius: 999px;
  cursor: pointer;
  font-size: 15.5px;
  font-weight: 700;
  color: var(--clone-muted);
  user-select: none;
  border: 2.5px solid transparent;
  background: transparent;
  transition: background 0.12s, color 0.12s;
}

.clone-tabs button.active {
  background: var(--clone-pink);
  color: #fff;
  font-weight: 900;
  border-color: var(--clone-shadow);
}

.clone-panel {
  padding: 22px;
}

.clone-seg {
  display: flex;
  justify-content: center;
  background: var(--clone-bg);
  border: 2.5px solid var(--clone-shadow);
  border-radius: 999px;
  padding: 4px;
  gap: 4px;
  margin: 0 auto 18px;
  max-width: 300px;
}

.clone-seg button {
  flex: 1;
  border: 2.5px solid transparent;
  background: transparent;
  padding: 9px 0;
  min-height: 44px;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  color: var(--clone-muted);
  border-radius: 999px;
}

.clone-seg button.active {
  background: var(--clone-mint);
  color: var(--clone-shadow);
  font-weight: 900;
  border-color: var(--clone-shadow);
  box-shadow: 2px 2px 0 var(--clone-shadow);
}

.clone-drop {
  border: 2.5px dashed #f5a623;
  border-radius: 20px;
  padding: 38px 16px;
  text-align: center;
  color: var(--clone-ink);
  cursor: pointer;
  background: var(--clone-bg);
  transition: border-color 0.12s, background 0.12s;
  font-size: 16px;
  font-weight: 800;
}

.clone-drop:hover,
.clone-drop.over {
  border-color: var(--clone-pink);
  background: var(--clone-cream);
}

.clone-up-ic {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--clone-yellow);
  border: 2.5px solid var(--clone-shadow);
  color: var(--clone-shadow);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 14px;
  box-shadow: 3px 3px 0 var(--clone-shadow);
}

.clone-size-hint {
  color: var(--clone-subtle);
  font-size: 12.5px;
  font-weight: 600;
}

.clone-fname {
  color: var(--clone-ink);
  font-weight: 800;
  word-break: break-all;
  font-size: 15.5px;
}

.clone-fmeta {
  color: var(--clone-subtle);
  font-size: 12.5px;
  margin-top: 5px;
  font-weight: 600;
}

.clone-rm {
  color: var(--clone-pink);
  font-size: 13px;
  font-weight: 800;
  margin-top: 6px;
  display: inline-block;
  padding: 12px 14px;
}

.clone-hidden-input {
  display: none;
}

.clone-textarea,
.clone-otp input,
.clone-field input,
.clone-opts select {
  font-family: inherit;
  border: 2.5px solid var(--clone-shadow);
  color: var(--clone-ink);
  box-shadow: 3px 3px 0 var(--clone-shadow);
}

.clone-textarea {
  width: 100%;
  border-radius: 18px;
  padding: 14px;
  font-size: 16px;
  line-height: 1.65;
  resize: vertical;
  background: var(--clone-bg);
}

.clone-opts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 12px;
  align-items: center;
  margin: 20px 0;
  font-size: 14px;
  font-weight: 700;
  color: var(--clone-ink);
}

.clone-opts select {
  padding: 9px 34px 9px 16px;
  border-radius: 999px;
  font-size: 16px;
  font-weight: 800;
  background-color: var(--clone-mint);
  color: var(--clone-shadow);
  cursor: pointer;
  min-height: 46px;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%2322252D' stroke-width='1.8' stroke-linecap='round'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 12px center;
}

.clone-custom-exp {
  margin: -8px 0 18px;
}

.clone-records-link {
  margin-left: auto;
  border: 2.5px solid var(--clone-shadow);
  border-radius: 999px;
  background: var(--clone-pink-soft);
  color: var(--clone-ink);
  padding: 8px 14px;
  min-height: 42px;
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  box-shadow: 3px 3px 0 var(--clone-shadow);
}

.clone-exp-burn {
  display: inline-flex;
  align-items: center;
  min-height: 46px;
  padding: 9px 18px;
  border: 2.5px solid var(--clone-shadow);
  border-radius: 999px;
  background: var(--clone-pink-soft);
  color: var(--clone-ink);
  font-size: 15px;
  font-weight: 800;
  box-shadow: 3px 3px 0 var(--clone-shadow);
}

.clone-checks {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 22px;
  margin: -4px 0 18px;
}

.clone-check {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  user-select: none;
  font-size: 14px;
  font-weight: 800;
  color: var(--clone-ink);
  position: relative;
}

.clone-check.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.clone-check input {
  position: absolute;
  opacity: 0;
  width: 1px;
  height: 1px;
  pointer-events: none;
}

.clone-check-box {
  width: 24px;
  height: 24px;
  flex: none;
  border: 2.5px solid var(--clone-shadow);
  border-radius: 8px;
  background: var(--clone-card);
  box-shadow: 2px 2px 0 var(--clone-shadow);
  display: grid;
  place-items: center;
  transition: background 0.12s, transform 0.12s;
}

.clone-check input:checked + .clone-check-box {
  background: var(--clone-mint);
}

.clone-check input:checked + .clone-check-box::after {
  content: '';
  width: 5px;
  height: 11px;
  border: solid var(--clone-shadow);
  border-width: 0 2.6px 2.6px 0;
  transform: rotate(45deg) translate(-1px, -2px);
}

.clone-check input:focus-visible + .clone-check-box {
  outline: 3px solid var(--clone-mint);
  outline-offset: 2px;
}

.clone-check-label {
  display: flex;
  flex-direction: column;
  line-height: 1.35;
}

.clone-check-label small {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--clone-muted);
  margin-top: 2px;
}

.clone-send-hint {
  margin: -6px 0 18px;
  padding: 11px 14px;
  border: 2px dashed var(--clone-shadow);
  border-radius: 14px;
  background: var(--clone-cream);
  color: var(--clone-muted);
  font-size: 12.5px;
  font-weight: 700;
  line-height: 1.65;
}

.clone-enc-locked {
  margin-top: 14px;
  padding: 14px 16px;
  border: 2.5px dashed var(--clone-pink);
  border-radius: 16px;
  background: var(--clone-pink-soft);
  color: var(--clone-ink);
  font-size: 13.5px;
  font-weight: 800;
  line-height: 1.7;
}

.clone-enc-tag {
  display: inline-block;
  margin-left: 4px;
  padding: 1px 8px;
  border: 2px solid var(--clone-shadow);
  border-radius: 999px;
  background: var(--clone-mint-soft);
  color: var(--clone-ink);
  font-size: 11px;
  font-weight: 800;
  vertical-align: middle;
}

.clone-burn-note {
  margin-top: 12px;
  padding: 11px 14px;
  border: 2.5px dashed var(--clone-pink);
  border-radius: 14px;
  background: var(--clone-pink-soft);
  color: var(--clone-ink);
  font-size: 12.5px;
  font-weight: 800;
  line-height: 1.65;
}

.clone-cta-row {
  display: flex;
  gap: 10px;
}

.clone-btn {
  display: inline-block;
  background: var(--clone-pink);
  color: #fff;
  border: 3px solid var(--clone-shadow);
  border-radius: 999px;
  padding: 13px 28px;
  font-size: 16px;
  cursor: pointer;
  font-weight: 900;
  letter-spacing: 0.04em;
  min-height: 54px;
  box-shadow: 4px 4px 0 var(--clone-shadow);
  text-align: center;
  text-decoration: none;
  transition: transform 0.12s, box-shadow 0.12s, background 0.12s;
}

.clone-btn:hover {
  background: var(--clone-pink-hover);
}

.clone-btn:active {
  transform: translate(2px, 2px);
  box-shadow: 2px 2px 0 var(--clone-shadow);
}

.clone-btn:disabled {
  background: var(--clone-pink-soft);
  color: var(--clone-subtle);
  cursor: not-allowed;
}

.clone-cta {
  flex: 1;
}

.clone-grey {
  background: var(--clone-card);
  color: var(--clone-ink);
  font-weight: 800;
  letter-spacing: 0;
  padding: 10px 20px;
}

.clone-grey:hover {
  background: var(--clone-cream);
}

.clone-block-btn {
  display: block;
  width: 100%;
  margin-top: 12px;
}

.clone-blocked {
  text-align: center;
  padding: 24px 12px;
  border: 2.5px dashed var(--clone-subtle);
  border-radius: 20px;
}

.clone-blocked-title {
  font-size: 16px;
  font-weight: 900;
}

.clone-blocked-desc {
  color: var(--clone-muted);
  margin: 8px 0 16px;
  font-size: 13.5px;
}

.clone-progress {
  height: 14px;
  background: var(--clone-cream);
  border: 2.5px solid var(--clone-shadow);
  border-radius: 999px;
  overflow: hidden;
  margin: 16px 0;
}

.clone-progress i {
  display: block;
  height: 100%;
  width: 0;
  background: var(--clone-mint);
  transition: width 0.15s;
}

.clone-msg {
  font-size: 13.5px;
  font-weight: 600;
  margin-top: 12px;
  line-height: 1.6;
  color: var(--clone-muted);
}

.clone-msg.err {
  color: #e11d48;
}

.clone-msg.ok {
  color: #0e9f7e;
}

.clone-result {
  border-top: 2.5px dashed var(--clone-line);
  margin-top: 22px;
  padding-top: 20px;
}

.clone-ok-line {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #0e9f7e;
  font-weight: 900;
  font-size: 15px;
  margin-bottom: 10px;
}

.clone-code-cells {
  display: flex;
  gap: 8px;
  justify-content: center;
  margin: 18px 0 8px;
}

.clone-code-cell {
  width: 52px;
  height: 62px;
  padding: 0;
  border: 2.5px solid var(--clone-shadow);
  background: var(--clone-cream);
  border-radius: 13px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 27px;
  font-weight: 900;
  color: var(--clone-shadow);
  box-shadow: 3px 3px 0 var(--clone-shadow);
  cursor: pointer;
  transition: transform 0.12s, box-shadow 0.12s;
}

.clone-code-cell:hover {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 var(--clone-shadow);
}

.clone-code-cell:active {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 var(--clone-shadow);
}

.clone-code-cell:nth-child(1) {
  background: var(--clone-pink-soft);
  transform: rotate(-2deg);
}

.clone-code-cell:nth-child(3) {
  background: var(--clone-yellow);
  transform: rotate(1.5deg);
}

.clone-code-cell:nth-child(5) {
  background: var(--clone-mint-soft);
  transform: rotate(-1deg);
}

.clone-code-label {
  text-align: center;
  color: var(--clone-subtle);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 5px;
  margin-bottom: 16px;
}

.clone-field {
  display: flex;
  gap: 9px;
  margin-bottom: 12px;
}

.clone-field input {
  flex: 1;
  border-radius: 14px;
  padding: 11px 13px;
  font-size: 16px;
  font-family: ui-monospace, Menlo, Consolas, monospace;
  background: var(--clone-bg);
  min-width: 0;
  color: var(--clone-muted);
  box-shadow: 3px 3px 0 var(--clone-shadow);
}

.clone-field button {
  flex: none;
  padding: 0 18px;
  border: 2.5px solid var(--clone-shadow);
  background: var(--clone-mint);
  color: var(--clone-shadow);
  border-radius: 14px;
  cursor: pointer;
  font-size: 13.5px;
  min-height: 48px;
  font-weight: 900;
  box-shadow: 3px 3px 0 var(--clone-shadow);
}

.clone-field button:hover {
  background: #25b3a4;
}

.clone-note {
  font-size: 12.5px;
  color: var(--clone-subtle);
  line-height: 1.75;
}

.clone-result-extras {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: center;
  justify-content: center;
  margin-top: 14px;
}

.clone-qr-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 10px;
  background: #fff;
  border: 2.5px solid var(--clone-shadow);
  border-radius: 16px;
  box-shadow: 3px 3px 0 var(--clone-shadow);
  color: var(--clone-subtle);
  font-size: 12px;
  font-weight: 700;
}

.clone-result-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.clone-result-actions .clone-btn {
  font-size: 13px;
  min-height: 44px;
  padding: 8px 16px;
}

.clone-otp {
  display: flex;
  gap: 12px;
  justify-content: center;
  margin: 10px 0 22px;
}

.clone-otp input {
  width: 64px;
  height: 78px;
  border-radius: 16px;
  text-align: center;
  font-family: ui-monospace, Menlo, Consolas, monospace;
  font-size: 31px;
  font-weight: 900;
  text-transform: uppercase;
  background: var(--clone-card);
  padding: 0;
  caret-color: var(--clone-pink);
  color: var(--clone-shadow);
  box-shadow: 4px 4px 0 var(--clone-shadow);
}

.clone-panel-pick {
  min-height: 480px;
}

.clone-pick-head {
  text-align: center;
  margin: 4px 0 18px;
}

.clone-pick-head h2 {
  margin: 0;
  font-size: 21px;
  font-weight: 900;
  letter-spacing: 3px;
  color: var(--clone-ink);
}

.clone-pick-head p {
  margin: 9px auto 0;
  max-width: 430px;
  color: var(--clone-muted);
  font-size: 13.5px;
  font-weight: 600;
  line-height: 1.7;
}

.clone-pick-actions {
  margin-top: 2px;
}

.clone-pick-actions .clone-cta {
  min-height: 58px;
  font-size: 17px;
}

.clone-pick-tips {
  margin-top: 18px;
  padding: 16px 18px;
  border: 2.5px solid var(--clone-shadow);
  border-radius: 18px;
  background: var(--clone-bg);
  box-shadow: 3px 3px 0 var(--clone-shadow);
}

.clone-pick-tips b {
  display: block;
  font-size: 14px;
  font-weight: 900;
  color: var(--clone-ink);
  margin-bottom: 8px;
}

.clone-pick-tips ul {
  margin: 0;
  padding-left: 18px;
  color: var(--clone-muted);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.9;
}

.clone-otp input:focus {
  outline: 3px solid var(--clone-mint);
  outline-offset: 0;
  background: var(--clone-cream);
  transform: translateY(-2px);
}

.clone-otp input.filled {
  background: var(--clone-pink-soft);
}

.clone-info-line {
  font-size: 13.5px;
  color: var(--clone-muted);
  margin: 16px 0 4px;
  line-height: 1.85;
  background: var(--clone-bg);
  border: 2.5px solid var(--clone-shadow);
  border-radius: 16px;
  padding: 11px 15px;
}

.clone-info-line :deep(b) {
  color: var(--clone-ink);
}

.clone-text-out-wrap {
  margin-top: 14px;
}

.clone-text-out-btns {
  display: flex;
  margin-top: 10px;
}

.clone-text-out-btns .clone-btn {
  font-size: 13px;
  min-height: 44px;
}

.clone-file-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 8px;
  padding: 10px 12px;
  background: var(--clone-card);
  border: 3px solid var(--clone-shadow);
  border-radius: 18px;
  box-shadow: 3px 3px 0 var(--clone-shadow);
}

.clone-file-info {
  flex: 1;
  min-width: 0;
  text-align: left;
}

.clone-file-name {
  font-weight: 800;
  word-break: break-all;
}

.clone-file-size {
  font-size: 13px;
  opacity: 0.65;
  margin-top: 2px;
}

.clone-btn.download-btn {
  flex: none;
  min-height: 44px;
  padding: 8px 20px;
  font-size: 15px;
}

.clone-reply-send {
  margin-top: 14px;
}

.clone-pick-note {
  margin-top: 14px;
}

.clone-feats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin-top: 22px;
}

.clone-feat {
  border: 2.5px solid var(--clone-shadow);
  border-radius: 18px;
  padding: 20px 12px;
  text-align: center;
  box-shadow: 4px 4px 0 var(--clone-shadow);
  background: var(--clone-pink-soft);
}

.clone-feat-1 {
  transform: rotate(-1.2deg);
}

.clone-feat-2 {
  background: var(--clone-mint-soft);
  transform: rotate(0.8deg);
}

.clone-feat-3 {
  background: var(--clone-cream);
  transform: rotate(-0.8deg);
}

.clone-fi {
  width: 46px;
  height: 46px;
  border-radius: 50%;
  background: #fff;
  border: 2.5px solid var(--clone-shadow);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 11px;
}

.clone-feat b {
  display: block;
  font-size: 15px;
  font-weight: 900;
  margin-bottom: 4px;
  color: var(--clone-shadow);
}

.clone-feat span {
  font-size: 12px;
  color: var(--clone-muted);
  font-weight: 600;
  line-height: 1.55;
  display: block;
}

.clone-shell-dark .clone-feat b,
.clone-shell-dark .clone-code-cell,
.clone-shell-dark .clone-otp input,
.clone-shell-dark .clone-hero h1 em,
.clone-shell-dark .clone-seg button.active,
.clone-shell-dark .clone-opts select,
.clone-shell-dark .clone-exp-burn,
.clone-shell-dark .clone-field button,
.clone-shell-dark .clone-code-cell:nth-child(3) {
  color: #22252d;
}

.clone-shell-dark .clone-fi,
.clone-shell-dark .clone-qr-box {
  background: #fff;
}

.clone-shell-dark .clone-qr-box {
  color: #5b6472;
}

.clone-footer {
  background: var(--clone-bg);
  padding-bottom: calc(20px + env(safe-area-inset-bottom));
}

.clone-footer-in {
  max-width: 760px;
  margin: 0 auto;
  padding: 8px 16px 0;
  color: var(--clone-subtle);
  font-size: 12.5px;
  font-weight: 600;
  line-height: 1.8;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  text-align: center;
}

.clone-footer-link {
  border: none;
  background: transparent;
  color: var(--clone-pink);
  font-size: 12.5px;
  font-weight: 800;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 3px;
}

.clone-shell :deep(.theme-switcher-trigger),
.clone-shell :deep(button),
.clone-shell :deep(select),
.clone-shell :deep(input) {
  font-family: inherit;
}

.clone-shell :deep(button.rounded-full) {
  backdrop-filter: none;
}

@media (max-width: 640px) {
  .clone-hero-in {
    padding-top: 26px;
  }

  .clone-hero h1 {
    font-size: 33px;
  }

  .clone-hero h1 em {
    margin-left: 8px;
  }

  .clone-hero p {
    font-size: 13.5px;
  }

  .clone-sticker-s1 {
    left: 0;
    top: 8px;
  }

  .clone-sticker-s2 {
    right: 0;
    top: 118px;
  }

  .clone-main {
    padding: 0 12px;
    margin-top: 18px;
  }

  .clone-card {
    box-shadow: 5px 5px 0 var(--clone-shadow);
  }

  .clone-tabs {
    margin: 16px 16px 0;
  }

  .clone-panel {
    padding: 18px 16px 20px;
  }

  .clone-drop {
    padding: 34px 12px;
  }

  .clone-code-cells {
    gap: 7px;
  }

  .clone-code-cell {
    width: 45px;
    height: 55px;
    font-size: 24px;
  }

  .clone-otp {
    gap: 8px;
  }

  .clone-otp input {
    width: 50px;
    height: 62px;
    font-size: 25px;
    border-radius: 13px;
  }

  .clone-panel-pick {
    min-height: 0;
  }

  .clone-feat {
    padding: 15px 6px;
  }

  .clone-feat b {
    font-size: 13.5px;
  }

  .clone-feat span {
    font-size: 11px;
  }

  .clone-feats {
    gap: 10px;
  }

  .clone-textarea,
  .clone-opts select,
  .clone-field input {
    font-size: 16px;
  }

  .clone-btn {
    padding: 13px 16px;
  }

  .clone-grey {
    padding: 10px 16px;
  }

  .clone-logo {
    font-size: 17px;
  }
}

@media (max-width: 560px) {
  .clone-opts {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }

  .clone-opts > span {
    grid-column: 1 / -1;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .clone-records-link {
    margin-left: 0;
  }
}

@media (max-width: 380px) {
  .clone-hero h1 {
    font-size: 29px;
  }

  .clone-otp,
  .clone-code-cells {
    gap: 6px;
  }

  .clone-otp input {
    width: 42px;
    height: 54px;
    font-size: 22px;
  }

  .clone-code-cell {
    width: 40px;
    height: 52px;
    font-size: 21px;
  }

  .clone-sticker {
    font-size: 11px;
    padding: 3px 10px;
  }
}

@media (min-width: 1024px) {
  .clone-hero-in {
    padding-top: 48px;
  }

  .clone-hero h1 {
    font-size: 46px;
  }

  .clone-panel {
    padding: 26px 30px 28px;
  }

  .clone-tabs {
    margin: 24px 30px 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .clone-shell *,
  .clone-shell *::before,
  .clone-shell *::after {
    transition-duration: 0.01ms !important;
    animation-duration: 0.01ms !important;
  }
}
</style>
