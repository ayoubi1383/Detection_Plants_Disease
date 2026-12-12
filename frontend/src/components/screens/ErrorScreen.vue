<script setup>
import usePdd from '../../composables/usePdd.js'
import BaseButton from '../core/BaseButton.vue'

const { state, go } = usePdd()

const reasons = [
  'Image is blurry or poorly lit.',
  'The leaf is partially out of frame.',
  'Unsupported or uncommon plant type.',
]
</script>

<template>
  <div class="mx-auto max-w-[576px] px-6 pb-16 pt-10 text-center">
    <span class="mx-auto mb-5 grid h-[52px] w-16 place-items-center rounded-xl bg-[#ffe2e2]">
      <svg viewBox="0 0 24 24" width="26" height="26" fill="none">
        <path d="M12 8v5" stroke="#b42318" stroke-width="2" stroke-linecap="round" />
        <circle cx="12" cy="16.2" r="1.1" fill="#b42318" />
        <circle cx="12" cy="12" r="9" stroke="#b42318" stroke-width="2" />
      </svg>
    </span>

    <h2 class="text-2xl font-bold">Analysis Could Not Be Completed</h2>
    <p class="mb-4 mt-3 text-base leading-relaxed text-[#6a7282]">
      تصویر ارسالی با اطمینان کافی قابل تحلیل نبود. این می‌تواند به‌دلیل کیفیت تصویر، نوع
      گیاه پشتیبانی‌نشده، یا خارج بودن شرایط از محدودهٔ آموزش مدل باشد.
    </p>

    <p
      v-if="state.errorMessage"
      class="mx-auto mb-6 max-w-[480px] rounded-lg border border-[#fda29b] bg-[#ffe2e2] px-4 py-3 text-sm text-[#b42318]"
    >
      {{ state.errorMessage }}
    </p>

    <div class="mb-5 rounded-xl border border-[#f3f4f6] bg-white p-5 text-left shadow-sm">
      <h3 class="mb-4 text-sm font-semibold text-[#364153]">Possible Reasons</h3>
      <ul class="flex flex-col gap-2.5">
        <li v-for="reason in reasons" :key="reason" class="relative pl-[18px] text-sm text-[#364153]">
          <span class="absolute left-0 top-2 h-1.5 w-1.5 rounded-full bg-[#b42318]" />
          {{ reason }}
        </li>
      </ul>
    </div>

    <div class="mb-6 rounded-xl border border-[#f3f4f6] bg-white p-5 text-left shadow-sm">
      <h3 class="mb-3 text-sm font-semibold text-[#364153]">Capture Guidance</h3>
      <p class="text-sm text-[#364153]">
        از یک عکس واضح و با نور کافی استفاده کنید که برگ در مرکز کادر و کل تصویر را پر کند.
      </p>
    </div>

    <div class="flex justify-center">
      <BaseButton @click="go('upload')">Try Again</BaseButton>
    </div>
  </div>
</template>
