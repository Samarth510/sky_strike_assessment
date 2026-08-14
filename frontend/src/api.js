export async function fetchEvents({ location, artist, radius, dateFrom, dateTo, page }) {
  const params = new URLSearchParams({ radius })
  if (location) params.set('location', location)
  if (artist) params.set('artist', artist)
  if (dateFrom) params.set('date_from', dateFrom)
  if (dateTo) params.set('date_to', dateTo)
  if (page) params.set('page', page)

  const res = await fetch(`/api/events?${params}`)
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Search failed (HTTP ${res.status})`)
  }
  return res.json()
}
