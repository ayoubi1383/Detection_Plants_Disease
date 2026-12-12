<script setup>
import usePdd from '../../composables/usePdd.js'

const { state } = usePdd()
</script>

<template>
  <div class="mx-auto max-w-[720px] px-6 pb-16 pt-12 text-center">
    <!-- Art + spinner -->
    <div class="relative mx-auto mb-6 h-32 w-32">
      <img
        :src="state.imageUrl"
        alt=""
        class="h-[120px] w-[120px] rounded-[10px] object-cover"
        style="box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15)"
      />
      <span
        class="absolute -inset-[18px] rounded-full border"
        style="
          border-color: rgba(0, 0, 0, 0.12);
          border-top-color: #16a34a;
          animation: pdd-spin 1.1s linear infinite;
        "
      />
    </div>

    <h2 class="inline-flex items-center gap-2.5 text-lg font-bold">
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none">
        <circle cx="12" cy="12" r="9" stroke="#16A34A" stroke-width="2.5" />
        <path
          d="M8 12.5l2.5 2.5L16 9.5"
          stroke="#16A34A"
          stroke-width="2.5"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
      Analyzing your plant leaf...
    </h2>
    <p class="my-3 text-sm text-[#6a7282]">
      Our AI is examining image quality, identifying the plant type,<br />
      and detecting possible disease signatures.
    </p>

    <!-- Processing steps -->
    <ol class="mx-auto flex max-w-[480px] flex-col gap-2.5 text-left">
      <li
        v-for="step in state.steps"
        :key="step.id"
        class="flex items-center gap-3.5 rounded-[10px] border border-[#f3f4f6] bg-white px-4 py-3.5 text-sm font-medium text-[#364153] transition-opacity"
        :class="{
          'opacity-35': !step.active && !step.done,
          'border-[#b9f8cf] opacity-100': step.done,
          'opacity-100': step.active,
        }"
      >
        <span class="relative grid h-5 w-5 flex-shrink-0 place-items-center rounded-full bg-[#dcfce7]">
          <template v-if="step.done">
            <svg viewBox="0 0 12 12" width="10" height="10" fill="none">
              <path
                d="M2.5 6.2l2.4 2.4 4.6-5"
                stroke="#fff"
                stroke-width="1.6"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </template>
          <template v-else-if="step.active">
            <span
              class="h-4 w-4 rounded-full border-2"
              style="
                border-color: #16a34a;
                border-top-color: transparent;
                animation: pdd-spin 0.9s linear infinite;
              "
            />
          </template>
        </span>
        {{ step.label }}
      </li>
    </ol>
  </div>
</template>

<style scoped>
  @keyframes pdd-spin {
    to {
      transform: rotate(360deg);
    }
  }
</style>