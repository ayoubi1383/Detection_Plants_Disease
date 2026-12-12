<script setup>
// دربارهٔ سامانه و محدودیت‌ها (پروپوزال بخش ۱۷ — بررسی عوامل کاهش دقت)
const limitations = [
  'کم بودن تصاویر برخی کالس‌ها (سیب‌زمینی سالم، توت‌فرنگی سالم، زنگ سرو-سیب).',
  'تفاوت شرایط تصاویر PlantVillage (پس‌زمینهٔ یکنواخت) با تصاویر واقعی کاربران.',
  'شباهت ظاهری عالئم چند بیماری.',
  'وجود نویز و پس‌زمینه‌های متنوع.',
  'نامتوازن بودن تعداد تصاویر کالس‌ها.',
  'کاهش دقت مدل در نور ضعیف.',
  'عدم امکان تشخیص بیماری‌هایی که در دادهٔ آموزشی وجود ندارند.',
  'تخمینی بودن درصد آسیب و ناحیهٔ بیمار.',
  'قطعی نبودن نتیجه بدون بررسی متخصص.',
]

const plants = [
  { fa: 'گوجه‌فرنگی', en: 'Tomato', classes: 10 },
  { fa: 'سیب‌زمینی', en: 'Potato', classes: 3 },
  { fa: 'فلفل', en: 'Pepper (bell)', classes: 2 },
  { fa: 'توت‌فرنگی', en: 'Strawberry', classes: 2 },
  { fa: 'سیب', en: 'Apple', classes: 4 },
]
</script>

<template>
  <div class="mx-auto max-w-[900px] px-6 pb-16 pt-10">
    <h2 class="text-2xl font-bold">About PlantCare AI</h2>
    <p class="mt-3 max-w-[680px] text-[15px] leading-relaxed text-[#6a7282]">
      این سامانه یک ابزار کمکی برای تشخیص اولیهٔ بیماری گیاهان از روی تصویر برگ است و جایگزین
      تشخیص قطعی متخصص گیاه‌پزشکی نیست. خروجی شامل نام گیاه، وضعیت سلامت، بیماری احتمالی،
      درصد اطمینان، کیفیت تصویر، درصد آسیب تخمینی و توصیه‌های عمومی مراقبتی است.
    </p>

    <section class="mt-8">
      <h3 class="mb-4 text-sm font-semibold text-[#364153]">گیاهان هدف (نسخهٔ MVP)</h3>
      <div class="overflow-hidden rounded-xl border border-[#f3f4f6] bg-white">
        <table class="w-full text-left text-sm">
          <thead class="bg-[#f0fdf4] text-[#008236]">
            <tr>
              <th class="px-4 py-3 font-semibold">گیاه</th>
              <th class="px-4 py-3 font-semibold">Plant</th>
              <th class="px-4 py-3 font-semibold">تعداد کالس</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in plants" :key="p.en" class="border-t border-[#f9fafb] text-[#364153]">
              <td class="px-4 py-3">{{ p.fa }}</td>
              <td class="px-4 py-3">{{ p.en }}</td>
              <td class="px-4 py-3">{{ p.classes }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="mt-8">
      <h3 class="mb-4 text-sm font-semibold text-[#364153]">محدودیت‌ها و عوامل کاهش دقت</h3>
      <ul class="flex flex-col gap-2.5 rounded-xl border border-[#f3f4f6] bg-white p-5">
        <li v-for="item in limitations" :key="item" class="relative pl-[18px] text-sm text-[#364153]">
          <span class="absolute left-0 top-2 h-1.5 w-1.5 rounded-full bg-[#f59e0b]" />
          {{ item }}
        </li>
      </ul>
    </section>
  </div>
</template>
