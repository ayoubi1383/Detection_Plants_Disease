// تنها نقطهٔ ارتباط فرانت با بک‌اند (پروپوزال بخش ۱۹.۳).
// آدرس سرور از VITE_API_BASE_URL خوانده می‌شود؛ اگر خالی باشد از proxy ویت استفاده می‌شود.

const BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')

/**
 * ارسال تصویر به POST /api/v1/predict
 * @param {File|Blob} file
 * @returns {Promise<object>} خروجی JSON مطابق قرارداد بخش ۱۹.۵
 */
export async function predictImage(file) {
  const form = new FormData()
  form.append('file', file, file.name || 'leaf.jpg')

  const res = await fetch(`${BASE_URL}/api/v1/predict`, {
    method: 'POST',
    body: form,
  })

  if (!res.ok) {
    let detail = `خطا در ارتباط با سرور (${res.status})`
    try {
      const body = await res.json()
      const msg = body?.detail ?? body?.message
      if (msg) detail = typeof msg === 'string' ? msg : JSON.stringify(msg)
    } catch {
      /* پاسخ JSON نبود */
    }
    throw new Error(detail)
  }

  return res.json()
}

export function apiBaseUrl() {
  return BASE_URL || '(proxy)'
}
