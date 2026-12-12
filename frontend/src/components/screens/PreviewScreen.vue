<script setup>
import usePdd from '../../composables/usePdd.js'
import BaseButton from '../core/BaseButton.vue'

const { state, go, analyze, readableSize } = usePdd()
</script>

<template>
  <div class="mx-auto max-w-[1400px] px-6 pb-16 pt-10">
    <!-- Heading -->
    <div class="mb-6">
      <a
        href="#upload"
        class="inline-flex items-center gap-1.5 text-sm text-[#6a7282] no-underline hover:text-[#364153]"
        @click.prevent="go('upload')"
      >
        <svg viewBox="0 0 16 16" width="16" height="16" fill="none">
          <path
            d="M10 3L5 8l5 5"
            stroke="currentColor"
            stroke-width="1.8"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
        Back
      </a>
      <h2 class="mt-3 text-2xl font-bold">Image Preview</h2>
      <p class="text-sm text-[#6a7282]">Review your image before running the analysis</p>
    </div>

    <!-- Preview + File info -->
    <div class="grid items-start gap-6 lg:grid-cols-[1.2fr_1fr]">
      <figure class="overflow-hidden rounded-xl border border-[#f3f4f6] bg-white">
        <img
          :src="state.imageUrl"
          alt="Uploaded leaf preview"
          class="block max-h-[440px] w-full bg-[#f0fdf4] object-contain"
        />
        <figcaption class="px-4 py-3 text-[13px] text-[#99a1af]">{{ state.fileName }}</figcaption>
      </figure>

      <aside class="rounded-xl border border-[#f3f4f6] bg-white p-5 shadow-sm">
        <h3 class="mb-4 text-sm font-semibold text-[#364153]">File Information</h3>
        <div class="flex flex-col">
          <div class="flex items-center justify-between border-b border-[#f9fafb] px-1 py-3 text-sm">
            <span class="text-[#6a7282]">Filename</span>
            <strong class="font-semibold text-[#101828]">{{ state.fileName }}</strong>
          </div>
          <div class="flex items-center justify-between border-b border-[#f9fafb] px-1 py-3 text-sm">
            <span class="text-[#6a7282]">File size</span>
            <strong class="font-semibold text-[#101828]">{{ readableSize }}</strong>
          </div>
          <div class="flex items-center justify-between border-b border-[#f9fafb] px-1 py-3 text-sm">
            <span class="text-[#6a7282]">Dimensions</span>
            <strong class="font-semibold text-[#101828]">
              {{ state.dims ? `${state.dims.width} × ${state.dims.height} px` : '…' }}
            </strong>
          </div>
          <div class="flex items-center justify-between px-1 py-3 text-sm">
            <span class="text-[#6a7282]">Status</span>
            <strong class="font-bold text-[#008236]">Ready</strong>
          </div>
        </div>
      </aside>
    </div>

    <!-- Actions -->
    <div class="mt-7 flex flex-wrap justify-end gap-4">
      <BaseButton variant="outline" @click="go('upload')">Change image</BaseButton>
      <BaseButton @click="analyze">Analyze image</BaseButton>
    </div>
  </div>
</template>