<script setup>
/**
 * PlantCare AI — BaseButton
 * Reusable button with design-system variants.
 */
defineProps({
  variant: {
    type: String,
    default: 'primary', // 'primary' | 'outline' | 'danger' | 'sm'
  },
})

const variantClasses = {
  primary: 'bg-[#016630] text-white hover:opacity-90',
  outline: 'bg-transparent text-[#016630] border border-[#016630] hover:bg-[#f0fdf4]',
  danger: 'bg-transparent text-[#b42318] border border-[#fda29b] hover:bg-[#ffe2e2]',
  sm: 'bg-[#016630] text-white h-8 px-4 text-sm',
}
</script>

<template>
  <button
    type="button"
    class="inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2.5 font-medium text-sm transition active:translate-y-px whitespace-nowrap"
    :class="variantClasses[variant]"
  >
    <slot />
  </button>
</template>