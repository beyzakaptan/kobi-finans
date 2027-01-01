// Garsonun (FastAPI) adresi
export const API = 'http://127.0.0.1:8000'

// 1234.5 -> "1.234,50 ₺"
export function para(tutar) {
  return Number(tutar).toLocaleString('tr-TR', { style: 'currency', currency: 'TRY' })
}

// "2026-12-08" -> "8 Ara"
export function kisaTarih(metin) {
  return new Date(metin).toLocaleDateString('tr-TR', { day: 'numeric', month: 'short' })
}
