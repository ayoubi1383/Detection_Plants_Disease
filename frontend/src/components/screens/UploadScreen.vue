<script setup>
import { ref } from 'vue'
import usePdd, { ACCEPTED_IMAGE, MAX_FILE_BYTES, SCREENS } from '../../composables/usePdd.js'
import BaseButton from '../core/BaseButton.vue'

const { setFile, resolveDims, go } = usePdd()

const fileInput = ref(null)
const isDragging = ref(false)

const samples = ['Tomato · Late Blight', 'Potato · Early Blight', 'Apple · Scab']

function openPicker() {
  fileInput.value?.click()
}

function openCamera() {
  fileInput.value.setAttribute('accept', 'image/*;capture=camera')
  fileInput.value.click()
  setTimeout(() => fileInput.value.setAttribute('accept', 'image/*'), 0)
}

function onInputChange(e) {
  const file = e.target.files?.[0]
  if (file) loadFile(file)
  e.target.value = ''
}

function onDrop(e) {
  isDragging.value = false
  const file = e.dataTransfer?.files?.[0]
  if (file) loadFile(file)
}

function loadFile(file) {
  if (!ACCEPTED_IMAGE.test(file.type)) {
    alert('Please upload an image file (JPG, JPEG, PNG, WEBP).')
    return
  }
  if (file.size > MAX_FILE_BYTES) {
    alert('Image exceeds the 10 MB limit.')
    return
  }

  const url = URL.createObjectURL(file)
  setFile({ file, url, name: file.name, size: file.size })

  const img = new Image()
  img.onload = () => resolveDims(img.naturalWidth, img.naturalHeight)
  img.src = url

  go(SCREENS.preview)
}

// یک تصویر نمونهٔ واقعی (PNG) می‌سازد تا با بک‌اند کار کند
function useSample() {
  const size = 512
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size
  const ctx = canvas.getContext('2d')

  ctx.fillStyle = '#DCFCE7'
  ctx.fillRect(0, 0, size, size)
  ctx.fillStyle = '#16A34A'
  ctx.beginPath()
  ctx.ellipse(size / 2, size / 2 - 20, 150, 190, 0, 0, Math.PI * 2)
  ctx.fill()
  ctx.strokeStyle = '#065F46'
  ctx.lineWidth = 8
  ctx.beginPath()
  ctx.moveTo(size / 2, size / 2 - 190)
  ctx.lineTo(size / 2, size - 90)
  ctx.stroke()
  ctx.fillStyle = 'rgba(120, 53, 15, 0.45)'
  ctx.beginPath()
  ctx.ellipse(size / 2 + 60, size / 2 - 40, 42, 28, 0.4, 0, Math.PI * 2)
  ctx.fill()

  canvas.toBlob((blob) => {
    const file = new File([blob], 'sample-leaf.png', { type: 'image/png' })
    const url = URL.createObjectURL(file)
    setFile({ file, url, name: file.name, size: file.size })
    resolveDims(size, size)
    go(SCREENS.preview)
  }, 'image/png')
}

function onDragOver(e) {
  e.preventDefault()
  isDragging.value = true
}

function onDragLeave(e) {
  e.preventDefault()
  isDragging.value = false
}
</script>

<template>
  <div class="mx-auto max-w-[720px] px-6 pb-16 pt-10">
    <!-- Hero -->
    <div class="pb-10 text-center">
      <span
        class="inline-flex items-center gap-3 rounded-full border border-[#b9f8cf] bg-[#f0fdf4] px-3.5 py-1.5 text-xs font-semibold text-[#008236]"
      >
        <span class="h-1.5 w-1.5 rounded-full bg-[#00c950]" />
        AI-Powered Diagnostics
      </span>
      <h1 class="mt-5 text-4xl font-bold leading-tight tracking-tight md:text-5xl">
        Detect Plant Diseases<br />from a Leaf Image
      </h1>
      <p class="mx-auto mt-4 max-w-[640px] text-base leading-relaxed text-[#6a7282] md:text-lg">
        تصویری واضح از برگ گیاه بارگذاری کنید و در لحظه یک تشخیص اولیهٔ هوش‌مصنوعی — همراه با
        بیماری احتمالی، میزان اطمینان و توصیهٔ مراقبتی — دریافت کنید.
      </p>
    </div>

    <!-- Upload area -->
    <div
      class="cursor-pointer rounded-xl border-2 border-dashed border-[#86efac] bg-[#f0fdf4] px-6 py-10 text-center transition-colors"
      :class="{ 'border-[#16a34a] bg-[#dcfce7]': isDragging }"
      @click="openPicker"
      @dragover="onDragOver"
      @dragleave="onDragLeave"
      @drop="onDrop"
    >
      <span class="mx-auto mb-5 grid h-[60px] w-20 place-items-center rounded-[10px] border border-[#b9f8cf] bg-white">
        <svg viewBox="0 0 24 24" width="32" height="32" fill="none">
          <path
            d="M12 16V4m0 0L7 9m5-5l5 5"
            stroke="#016630"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
          <path d="M4 20h16" stroke="#016630" stroke-width="2" stroke-linecap="round" />
        </svg>
      </span>

      <p class="text-lg font-semibold text-[#364153]">Drag &amp; drop your leaf image here</p>
      <p class="mb-6 text-sm text-[#99a1af]">or click anywhere in this area to browse</p>

      <div class="flex items-center justify-center gap-3.5">
        <BaseButton @click.stop="openPicker">Upload image</BaseButton>
        <span class="text-base text-[#d1d5dc]">or</span>
        <BaseButton variant="outline" @click.stop="openCamera">Use camera</BaseButton>
      </div>

      <p class="mt-5 text-xs text-[#99a1af]">Supported formats: JPG, JPEG, PNG, WEBP · Max 10 MB</p>
    </div>

    <!-- Sample picker -->
    <div class="mt-8 text-center">
      <p class="mb-3 text-[13px] text-[#6a7282]">Try a sample leaf</p>
      <div class="flex flex-wrap justify-center gap-3">
        <button
          v-for="sample in samples"
          :key="sample"
          type="button"
          class="inline-flex items-center gap-2 rounded-lg border border-[#f3f4f6] bg-white px-3.5 py-2 text-[13px] text-[#364153] transition-colors hover:border-[#86efac]"
          @click="useSample"
        >
          <span
            class="h-6 w-6 rounded-md border border-[#b9f8cf]"
            style="
              background:
                radial-gradient(circle at 50% 60%, #16a34a 0 32%, transparent 33%),
                linear-gradient(180deg, #86efac 0 18%, transparent 18%),
                #dcfce7;
            "
          />
          {{ sample }}
        </button>
      </div>
    </div>

    <!-- Disclaimer -->
    <p class="mx-auto mt-9 max-w-[560px] text-center text-xs leading-relaxed text-[#6a7282]">
      Disclaimer: This tool provides an AI-based preliminary assessment only. Results are not a
      substitute for consultation with a qualified agronomist or plant pathologist.
    </p>

    <input ref="fileInput" type="file" accept="image/*" class="hidden" @change="onInputChange" />
  </div>
</template>
