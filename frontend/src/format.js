// JamBase dates are venue-local with no timezone, so local Date parsing is fine.

const DOW = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

export function dayBadge(iso) {
  const d = new Date(iso)
  if (isNaN(d)) return { dow: 'TBA', md: '' }
  return { dow: DOW[d.getDay()], md: `${MONTHS[d.getMonth()]} ${d.getDate()}` }
}

export function timeLabel(input) {
  const d = input instanceof Date ? input : new Date(input)
  if (isNaN(d)) return ''
  let h = d.getHours()
  const m = d.getMinutes()
  const ampm = h >= 12 ? 'PM' : 'AM'
  h = h % 12 || 12
  return m ? `${h}:${String(m).padStart(2, '0')} ${ampm}` : `${h} ${ampm}`
}

export function relativeLabel(iso) {
  const d = new Date(iso)
  if (isNaN(d)) return ''
  const today = new Date()
  const days = Math.round(
    (new Date(d.getFullYear(), d.getMonth(), d.getDate()) -
      new Date(today.getFullYear(), today.getMonth(), today.getDate())) / 86400000,
  )
  if (days < 0) return ''
  if (days === 0) return 'Tonight'
  if (days === 1) return 'Tomorrow'
  return `In ${days} days`
}

export function fullDateLabel(iso) {
  const d = new Date(iso)
  if (isNaN(d)) return 'Date TBA'
  const long = d.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })
  return `${long} · ${timeLabel(iso)}`
}

export function doorsLabel(value) {
  if (!value) return null
  const hm = /^(\d{1,2}):(\d{2})/.exec(value)
  if (hm && !value.includes('T')) {
    const d = new Date()
    d.setHours(Number(hm[1]), Number(hm[2]))
    return timeLabel(d) || value
  }
  return timeLabel(value) || value
}

export function priceLabel(min, currency) {
  if (min == null) return null
  if (min === 0) return 'FREE'
  const symbol = currency === 'USD' || !currency ? '$' : `${currency} `
  return `${symbol}${Number.isInteger(min) ? min : min.toFixed(2)}+`
}

// stable gradient per name, for events without artwork
export function artClass(name) {
  let hash = 0
  for (const ch of name) hash = (hash * 31 + ch.charCodeAt(0)) >>> 0
  return `art-${hash % 6}`
}

// "country-music" -> "country music"
export function genreLabel(genre) {
  return genre.replace(/-/g, ' ')
}

export function initials(name) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0].toUpperCase())
    .join('')
}

const iso = (d) => d.toISOString().slice(0, 10)
const localIso = (d) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
const plusDays = (n) => {
  const d = new Date()
  d.setDate(d.getDate() + n)
  return localIso(d)
}

export const PRESETS = [
  { id: 'all', label: 'All upcoming', range: () => ({}) },
  { id: 'tonight', label: 'Tonight', range: () => ({ dateFrom: plusDays(0), dateTo: plusDays(0) }) },
  {
    id: 'weekend',
    label: 'This weekend',
    range: () => {
      const today = new Date()
      const dow = today.getDay() // 0 Sun … 6 Sat
      const toFriday = dow === 0 ? 0 : 5 - dow // Sat/Sun → start today
      const start = Math.max(0, toFriday)
      const toSunday = dow === 0 ? 0 : 7 - dow
      return { dateFrom: plusDays(start), dateTo: plusDays(toSunday) }
    },
  },
  { id: 'week', label: 'Next 7 days', range: () => ({ dateFrom: plusDays(0), dateTo: plusDays(7) }) },
]
