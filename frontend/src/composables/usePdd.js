import { reactive, computed } from 'vue'
import { predictImage } from '../services/api.js'

/**
 * PlantCare AI — PDD shared store.
 * Single reactive instance shared across all screens via provide/inject.
 *
 * Screens: upload -> preview -> analyzing -> results | error
 */

export const SCREENS = {
  upload: 'upload',
  preview: 'preview',
  analyzing: 'analyzing',
  results: 'results',
  error: 'error',
}

const ANALYZE_STEPS = [
  { id: 0, label: 'Detecting leaf' },
  { id: 1, label: 'Validating image quality' },
  { id: 2, label: 'Identifying plant species' },
  { id: 3, label: 'Scanning for disease patterns' },
  { id: 4, label: 'Generating recommendations' },
]

export const MAX_FILE_BYTES = 10 * 1024 * 1024
export const ACCEPTED_IMAGE = /^image\/(png|jpe?g|gif|webp)$/

// ---- singleton reactive store ----
const state = reactive({
  screen: SCREENS.upload,
  file: null, // فایل خام برای ارسال به API
  imageUrl: null, // object URL برای پیش‌نمایش
  fileName: null,
  fileSize: null,
  dims: null,
  steps: ANALYZE_STEPS.map((s) => ({ ...s, done: false, active: false })),
  result: null, // پاسخ بک‌اند
  errorMessage: null, // پیام خطا
})

function go(name) {
  state.screen = name
}

function setFile({ file = null, url, name, size }) {
  state.file = file
  state.imageUrl = url
  state.fileName = name
  state.fileSize = size
  state.dims = null
}

function resolveDims(width, height) {
  state.dims = { width, height }
}

function clearSteps() {
  state.steps.forEach((s) => {
    s.done = false
    s.active = false
  })
}

/**
 * تحلیل تصویر: انیمیشن مراحل + فراخوانی واقعی API.
 */
async function analyze() {
  if (!state.file) {
    state.errorMessage = 'ابتدا یک تصویر انتخاب کنید.'
    go(SCREENS.error)
    return
  }

  clearSteps()
  state.result = null
  state.errorMessage = null
  go(SCREENS.analyzing)

  // پیشبرد انیمیشن مراحل
  let idx = 0
  const advance = () => {
    const prev = state.steps[idx - 1]
    const cur = state.steps[idx]
    if (prev) prev.done = true
    if (cur) cur.active = true
    idx += 1
  }
  advance()
  const timer = setInterval(() => {
    if (idx < state.steps.length) advance()
  }, 700)

  try {
    // حداقل زمان برای دیده‌شدن انیمیشن + درخواست واقعی
    const [result] = await Promise.all([
      predictImage(state.file),
      new Promise((resolve) => setTimeout(resolve, 1500)),
    ])
    clearInterval(timer)
    state.steps.forEach((s) => {
      s.done = true
      s.active = false
    })
    state.result = result
    if (result.status === 'no_leaf') {
      state.errorMessage = result.message || 'تصویر ارسالی برگ گیاه نیست.'
      go(SCREENS.error)
    } else {
      go(SCREENS.results)
    }
  } catch (err) {
    clearInterval(timer)
    state.errorMessage = err?.message || 'خطا در ارتباط با سرور.'
    go(SCREENS.error)
  }
}

function simulateError() {
  state.errorMessage = 'شبیه‌سازی خطا برای نمایش حالت ناموفق.'
  go(SCREENS.error)
}

// ---- derived ----
const currentStep = computed(() => state.steps.find((s) => s.active) ?? null)
const hasImage = computed(() => !!state.imageUrl)
const readableSize = computed(() => formatBytes(state.fileSize))

function formatBytes(bytes) {
  if (!bytes) return '—'
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function usePdd() {
  return {
    state,
    go,
    setFile,
    resolveDims,
    analyze,
    simulateError,
    currentStep,
    hasImage,
    readableSize,
  }
}

export default usePdd
