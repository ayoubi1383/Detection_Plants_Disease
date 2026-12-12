<script setup>
import { computed } from 'vue'
import usePdd from '../../composables/usePdd.js'
import BaseButton from '../core/BaseButton.vue'

const { state, go, simulateError } = usePdd()

const result = computed(() => state.result || {})

const confidencePct = computed(() => Math.round((result.value.confidence || 0) * 100))

function formatDisease(name, plant = result.value.plant) {
  if (!name) return ''
  let text = name
  if (plant && text.toLowerCase().startsWith(plant.toLowerCase() + '_')) {
    text = text.slice(plant.length + 1)
  }
  return text.replace(/_/g, ' ')
}

function candidateLabel(candidate) {
  const base = formatDisease(candidate.class_name, candidate.plant)
  return `${base} · ${Math.round((candidate.probability || 0) * 100)}%`
}

const diseaseLabel = computed(() => {
  const r = result.value
  if (!r || r.health === 'healthy') return 'Healthy'
  return formatDisease(r.disease) || 'Unknown'
})

const healthLabel = computed(() => {
  if (result.value.health === 'healthy') return 'Healthy'
  if (result.value.health === 'diseased') return 'Diseased'
  return ''
})

const plantLabel = computed(() => result.value.plant_fa || result.value.plant || '—')

const isDiseased = computed(() => result.value.health === 'diseased')

const qualityLabel = computed(() => {
  const map = { high: 'High', medium: 'Medium', acceptable: 'Acceptable', low: 'Low' }
  return map[result.value.image_quality] || '—'
})

const recommendations = computed(() => result.value.recommendations || [])

const qualityReasons = computed(() => result.value.quality_reasons || [])

const lowConfidenceReasons = computed(() => result.value.low_confidence_reasons || [])

const candidates = computed(() => result.value.candidates || [])

const today = new Date().toLocaleDateString(undefined, {
  weekday: 'long',
  month: 'long',
  day: 'numeric',
  year: 'numeric',
})

function exportReport() {
  const blob = new Blob([JSON.stringify(result.value, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'plant-diagnosis.json'
  a.click()
  URL.revokeObjectURL(url)
}
</script>

<template>
  <div class="mx-auto max-w-[1400px] px-6 pb-16 pt-10">
    <!-- Toolbar -->
    <div class="mb-7 flex flex-wrap items-end justify-between gap-5">
      <div>
        <h2 class="text-2xl font-bold">Analysis Results</h2>
        <p class="text-sm text-[#6a7282]">Analysis completed — {{ today }}</p>
      </div>
      <div class="flex flex-wrap gap-3">
        <BaseButton variant="danger" @click="simulateError">Simulate Error</BaseButton>
        <BaseButton variant="outline" @click="go('upload')">Analyze Another Image</BaseButton>
        <BaseButton @click="exportReport">Export Report</BaseButton>
      </div>
    </div>

    <!-- Content -->
    <div class="grid items-start gap-6 lg:grid-cols-[1.5fr_1fr]">
      <div class="flex flex-col gap-6">
        <article class="rounded-xl border border-[#f3f4f6] bg-white p-5 shadow-sm">
          <h3 class="mb-4 text-sm font-semibold text-[#364153]">Diagnosis Summary</h3>

          <div class="mb-3 flex flex-wrap items-center gap-2">
            <span
              class="inline-block rounded-full border border-[#b9f8cf] bg-[#f0fdf4] px-3 py-1 text-[13px] font-semibold text-[#008236]"
            >
              {{ diseaseLabel }}
            </span>
            <span class="text-[13px] text-[#6a7282]">
              {{ plantLabel }}<template v-if="healthLabel"> · {{ healthLabel }}</template>
            </span>
          </div>

          <p class="my-3 text-[15px] text-[#364153]">
            <template v-if="result.status === 'demo'">
              نتیجهٔ حالت دمو (مدل آموزش‌دیده بارگذاری نشده است).
            </template>
            <template v-else-if="result.health === 'healthy'">
              این برگ سالم به نظر می‌رسد.
            </template>
            <template v-else-if="result.low_confidence">
              به احتمال زیاد {{ formatDisease(result.disease) }} است، اما اطمینان مدل پایین است.
            </template>
            <template v-else>
              {{ formatDisease(result.disease) }} با اطمینان
              {{ confidencePct }}٪ تشخیص داده شد.
            </template>
          </p>

          <div class="flex items-center gap-3">
            <span class="text-[13px] text-[#6a7282]">Confidence</span>
            <span class="h-2 flex-1 overflow-hidden rounded-full bg-[#f0fdf4]">
              <span
                class="block h-full rounded-full bg-[#16a34a] transition-all"
                :style="{ width: confidencePct + '%' }"
              />
            </span>
            <strong class="text-sm font-bold">{{ confidencePct }}%</strong>
          </div>

          <div class="mt-5 grid gap-4 text-sm" :class="isDiseased ? 'grid-cols-2' : 'grid-cols-1'">
            <div class="rounded-lg border border-[#f3f4f6] p-3">
              <p class="text-[#6a7282]">Image quality</p>
              <strong class="font-semibold text-[#101828]">{{ qualityLabel }}</strong>
            </div>
            <div v-if="isDiseased" class="rounded-lg border border-[#f3f4f6] p-3">
              <p class="text-[#6a7282]">Leaf damage (est.)</p>
              <strong class="font-semibold text-[#101828]">{{ result.damage_percent ?? 0 }}%</strong>
            </div>
          </div>
        </article>

        <article class="rounded-xl border border-[#f3f4f6] bg-white p-5 shadow-sm">
          <h3 class="mb-4 text-sm font-semibold text-[#364153]">Treatment Recommendations</h3>
          <ul v-if="recommendations.length" class="flex flex-col gap-3">
            <li
              v-for="reco in recommendations"
              :key="reco"
              class="flex gap-2.5 text-sm text-[#364153]"
            >
              <span class="mt-[7px] h-2 w-2 flex-shrink-0 rounded-full bg-[#16a34a]" />
              {{ reco }}
            </li>
          </ul>
          <p v-else class="text-sm text-[#6a7282]">توصیه‌ای برای این نتیجه ثبت نشده است.</p>
        </article>
      </div>

      <aside class="flex flex-col gap-6">
        <article class="rounded-xl border border-[#f3f4f6] bg-white p-5 shadow-sm">
          <h3 class="mb-4 text-sm font-semibold text-[#364153]">Analyzed Image</h3>
          <img
            :src="result.heatmap_image || state.imageUrl"
            alt="Analyzed leaf"
            class="max-h-60 w-full rounded-lg bg-[#f0fdf4] object-contain"
          />
          <p class="mt-3 text-[13px] text-[#99a1af]">
            Source: {{ state.fileName }}
            <span v-if="result.heatmap_image"> · ناحیهٔ بیمار روی تصویر مشخص شده است</span>
          </p>
        </article>

        <div
          class="rounded-xl border p-5 shadow-sm"
          :class="(result.low_confidence || qualityReasons.length) ? 'border-[#fedf89] bg-[#fffaeb]' : 'border-[#f3f4f6] bg-white'"
        >
          <h3 class="mb-3 text-sm font-semibold text-[#364153]">
            {{ result.low_confidence ? 'Low Confidence' : (qualityReasons.length ? 'Image Quality Notes' : 'AI Assessment Note') }}
          </h3>
          <ul v-if="result.low_confidence && lowConfidenceReasons.length" class="flex flex-col gap-2">
            <li
              v-for="reason in lowConfidenceReasons"
              :key="reason"
              class="text-[13px] text-[#b54708]"
            >
              • {{ reason }}
            </li>
          </ul>
          <ul v-else-if="qualityReasons.length" class="flex flex-col gap-2">
            <li
              v-for="reason in qualityReasons"
              :key="reason"
              class="text-[13px] text-[#b54708]"
            >
              • {{ reason }}
            </li>
          </ul>
          <p v-else class="text-[13px] text-[#6a7282]">
            AI-assisted finding — verify with a plant pathologist before treatment.
          </p>
          <div v-if="candidates.length" class="mt-4 border-t border-[#f3f4f6] pt-3">
            <p class="mb-2 text-[12px] font-semibold text-[#6a7282]">Other possibilities</p>
            <ul class="flex flex-col gap-1.5">
              <li
                v-for="candidate in candidates"
                :key="candidate.class_name"
                class="text-[13px] text-[#6a7282]"
              >
                • {{ candidateLabel(candidate) }}
              </li>
            </ul>
          </div>
        </div>
      </aside>
    </div>

    <p class="mt-8 text-center text-xs text-[#6a7282]">
      {{ result.disclaimer || 'This result is an estimate, not a definitive diagnosis.' }}
    </p>
  </div>
</template>
