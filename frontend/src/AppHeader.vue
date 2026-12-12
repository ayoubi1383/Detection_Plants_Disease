<script setup>
import { useRouter } from 'vue-router'
import usePdd from './composables/usePdd.js'
import BaseButton from './components/core/BaseButton.vue'

const router = useRouter()
const { go } = usePdd()

function goHome() {
  go('upload')
  router.push('/')
}

function goAbout() {
  router.push('/about')
}
</script>

<template>
  <header
    class="sticky top-0 z-20 backdrop-blur-sm"
    style="background: rgba(255, 255, 255, 0.9)"
  >
    <div class="mx-auto flex h-16 max-w-[1400px] items-center gap-6 px-6">
      <a
        href="/"
        class="flex items-center gap-2.5 no-underline text-inherit"
        @click.prevent="goHome"
      >
        <span class="grid h-8 w-8 place-items-center rounded-lg bg-[#016630]">
          <svg viewBox="0 0 20 20" width="20" height="20" fill="none">
            <path
              d="M4 10.5l4 4 8-9"
              stroke="#fff"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </span>
        <span class="text-lg font-semibold tracking-tight">PlantCare AI</span>
      </a>

      <nav class="ml-auto hidden gap-7 md:flex" aria-label="Primary">
        <a
          href="/"
          class="text-sm text-[#6a7282] no-underline transition-colors hover:text-[#364153]"
          @click.prevent="goHome"
        >
          How it works
        </a>
        <a
          href="/"
          class="text-sm text-[#6a7282] no-underline transition-colors hover:text-[#364153]"
          @click.prevent="goHome"
        >
          Supported plants
        </a>
        <a
          href="/about"
          class="text-sm text-[#6a7282] no-underline transition-colors hover:text-[#364153]"
          @click.prevent="goAbout"
        >
          About
        </a>
      </nav>

      <BaseButton variant="sm" @click="goHome">Sign in</BaseButton>
    </div>
  </header>
</template>
