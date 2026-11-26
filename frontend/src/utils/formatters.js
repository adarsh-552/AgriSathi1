export function pickLang(record, baseKey, lang) {
  if (!record) return '';
  const suffix = lang === 'te' ? '_te' : '_en';
  return record[`${baseKey}${suffix}`] ?? record[`${baseKey}_en`] ?? '';
}

export function formatINR(value) {
  const num = Number(value);
  if (Number.isNaN(num)) return '₹0.00';
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(num);
}

export function formatDate(dateStr) {
  if (!dateStr) return '—';
  const dt = new Date(dateStr);
  if (Number.isNaN(dt.getTime())) return String(dateStr);
  return dt.toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  });
}

export function isSafeHttpUrl(url) {
  if (!url || typeof url !== 'string') return false;
  try {
    const parsed = new URL(url);
    return parsed.protocol === 'https:' || parsed.protocol === 'http:';
  } catch {
    return false;
  }
}

export const GENERATED_IMAGES = {
  hero: '/src/assets/images/hero_agrisathi_farm_1795673874971.jpg',
  paddy: '/src/assets/images/crop_paddy_field_1795673875105.jpg',
  cotton: '/src/assets/images/crop_cotton_field_1795673875197.jpg',
  farmerAvatar: '/src/assets/images/avatar_farmer_profile_1795673876134.jpg',
  expertAvatar: '/src/assets/images/avatar_expert_agronomist_1795673876423.jpg',
};
