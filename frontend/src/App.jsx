import { useEffect, useMemo, useRef, useState } from 'react'
import { fetchEvents } from './api.js'
import { genreLabel, PRESETS } from './format.js'
import EventCard from './components/EventCard.jsx'
import EventModal from './components/EventModal.jsx'

const RADII = [10, 25, 50, 100]

function pageList(current, total) {
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1)
  const wanted = [...new Set([1, current - 1, current, current + 1, total])]
    .filter((p) => p >= 1 && p <= total)
    .sort((a, b) => a - b)
  const out = []
  for (const p of wanted) {
    if (out.length && p - out[out.length - 1] > 1) out.push('…')
    out.push(p)
  }
  return out
}

function RadiusSelect({ value, onChange }) {
  const [open, setOpen] = useState(false)
  const ref = useRef(null)

  useEffect(() => {
    if (!open) return
    const onClick = (e) => !ref.current?.contains(e.target) && setOpen(false)
    const onKey = (e) => e.key === 'Escape' && setOpen(false)
    document.addEventListener('mousedown', onClick)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('mousedown', onClick)
      document.removeEventListener('keydown', onKey)
    }
  }, [open])

  return (
    <div className="dropdown" ref={ref}>
      <button
        type="button"
        className="dropdown-btn"
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        {value} mi
        <svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true">
          <path fill="currentColor" d="M7.4 9.4 12 14l4.6-4.6L18 10.8l-6 6-6-6z" />
        </svg>
      </button>
      {open && (
        <ul className="dropdown-list" role="listbox" aria-label="Radius">
          {RADII.map((r) => (
            <li key={r}>
              <button
                type="button"
                role="option"
                aria-selected={r === value}
                className={`dropdown-item${r === value ? ' dropdown-on' : ''}`}
                onClick={() => {
                  setOpen(false)
                  onChange(r)
                }}
              >
                {r} mi
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

export default function App() {
  const [location, setLocation] = useState('Austin')
  const [artist, setArtist] = useState('')
  const [radius, setRadius] = useState(25)
  const [preset, setPreset] = useState('all')

  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [activeGenres, setActiveGenres] = useState(new Set())
  const [selected, setSelected] = useState(null)

  const requestId = useRef(0)
  const firstRender = useRef(true)
  const nearMeCoords = useRef(null)

  async function search(presetId = preset, radiusMi = radius, page = 1) {
    if (!location.trim() && !artist.trim()) return
    const id = ++requestId.current
    setLoading(true)
    setError(null)
    try {
      const range = PRESETS.find((p) => p.id === presetId).range()
      const result = await fetchEvents({
        location: location.trim(),
        artist: artist.trim(),
        radius: radiusMi,
        page,
        ...range,
      })
      if (id !== requestId.current) return
      setData(result)
      setActiveGenres(new Set())
    } catch (err) {
      if (id !== requestId.current) return
      setError(err.message)
      setData(null)
    } finally {
      if (id === requestId.current) setLoading(false)
    }
  }

  // search on load, then debounced as the user types
  useEffect(() => {
    if (firstRender.current) {
      firstRender.current = false
      search()
      return
    }
    const timer = setTimeout(search, 500)
    return () => clearTimeout(timer)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [location, artist])

  function nearMe() {
    if (!navigator.geolocation) {
      setError('This browser does not support geolocation.')
      return
    }
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const { latitude, longitude } = pos.coords
        const coords = `${latitude.toFixed(4)}, ${longitude.toFixed(4)}`
        let label = coords
        try {
          // show a zip or city in the box instead of raw coordinates
          const res = await fetch(
            `https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${latitude}&longitude=${longitude}&localityLanguage=en`,
          )
          const info = await res.json()
          if (/^\d{5}$/.test(info.postcode || '')) label = info.postcode
          else if (info.city) label = info.city
        } catch {
          // keep coordinates
        }
        nearMeCoords.current = label === coords ? coords : null
        setLocation(label)
      },
      () => setError('Could not get your location. Check the browser permission and try again.'),
    )
  }

  async function pickPage(page) {
    await search(preset, radius, page)
    document.querySelector('.toolbar')?.scrollIntoView({ behavior: 'smooth' })
  }

  function pickPreset(id) {
    setPreset(id)
    search(id)
  }

  const genreOptions = useMemo(() => {
    if (!data) return []
    const counts = new Map()
    for (const event of data.events)
      for (const g of event.genres) counts.set(g, (counts.get(g) || 0) + 1)
    return [...counts.entries()].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([g]) => g)
  }, [data])

  const visibleEvents = useMemo(() => {
    if (!data) return []
    if (activeGenres.size === 0) return data.events
    return data.events.filter((e) => e.genres.some((g) => activeGenres.has(g)))
  }, [data, activeGenres])

  function toggleGenre(genre) {
    setActiveGenres((prev) => {
      const next = new Set(prev)
      next.has(genre) ? next.delete(genre) : next.add(genre)
      return next
    })
  }

  const usingNearMe = location.trim() === nearMeCoords.current
  const areaLabel = data?.location ? (usingNearMe ? 'you' : data.location.name) : null
  const totalShows = data ? data.pagination.total_items ?? data.events.length : 0
  const currentPage = data?.pagination.page || 1
  const totalPages = data?.pagination.total_pages || 1
  const hasDistances = data?.location && data.events.some((e) => e.distance_mi != null)

  return (
    <div className="page">
      <header className="header">
        <div className="brand">
          Pulse<span className="brand-dot">●</span>
        </div>
        <p className="tagline">live music near you</p>
      </header>

      <section className="hero">
        <h1>
          Find your <span className="grad-text">next night out</span>
        </h1>

        <form
          className="search"
          onSubmit={(e) => {
            e.preventDefault()
            search()
          }}
        >
          <button type="button" className="btn-locate" onClick={nearMe} aria-label="Shows near me">
            <svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true">
              <path
                fill="currentColor"
                d="M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zm9 3h-2.07A7 7 0 0 0 13 5.07V3h-2v2.07A7 7 0 0 0 5.07 11H3v2h2.07A7 7 0 0 0 11 18.93V21h2v-2.07A7 7 0 0 0 18.93 13H21v-2z"
              />
            </svg>
          </button>
          <input
            type="text"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder='City, zip, or "lat,lng"'
            aria-label="Location"
          />
          <input
            type="text"
            className="search-artist"
            value={artist}
            onChange={(e) => setArtist(e.target.value)}
            placeholder="Artist (optional)"
            aria-label="Artist"
          />
          <RadiusSelect
            value={radius}
            onChange={(r) => {
              setRadius(r)
              search(preset, r)
            }}
          />
          <button type="submit" className="btn btn-primary">
            Search
          </button>
        </form>

        <div className="presets" role="tablist" aria-label="Date range">
          {PRESETS.map((p) => (
            <button
              key={p.id}
              role="tab"
              aria-selected={preset === p.id}
              className={`chip${preset === p.id ? ' chip-on' : ''}`}
              onClick={() => pickPreset(p.id)}
            >
              {p.label}
            </button>
          ))}
        </div>
      </section>

      {data?.notice && <div className="banner">{data.notice}</div>}

      {data && !error && (
        <div className="toolbar">
          <span className="result-count">
            <strong>{totalShows}</strong> show{totalShows === 1 ? '' : 's'}
            {artist.trim() ? ` for "${artist.trim()}"` : ''}
            {areaLabel ? ` near ${areaLabel}` : ''}
            {activeGenres.size > 0 ? ` · ${visibleEvents.length} shown` : ''}
          </span>
          {genreOptions.length > 1 && (
            <div className="genre-chips">
              {genreOptions.map((g) => (
                <button
                  key={g}
                  className={`chip chip-sm${activeGenres.has(g) ? ' chip-on' : ''}`}
                  onClick={() => toggleGenre(g)}
                >
                  {genreLabel(g)}
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      {data && !error && hasDistances && (
        <p className="hint">
          Distances are straight-line miles from{' '}
          {usingNearMe ? 'your location' : `the center of ${data.location.name}`}.
        </p>
      )}

      <main>
        {loading && !data && (
          <div className="grid" aria-hidden="true">
            {Array.from({ length: 8 }, (_, i) => (
              <div key={i} className="card skeleton">
                <div className="card-media shimmer" />
                <div className="card-body">
                  <div className="sk-line shimmer" style={{ width: '70%' }} />
                  <div className="sk-line shimmer" style={{ width: '50%' }} />
                </div>
              </div>
            ))}
          </div>
        )}

        {error && !loading && (
          <div className="state state-error">
            <p>{error}</p>
            <button className="btn btn-ghost" onClick={() => search()}>
              Try again
            </button>
          </div>
        )}

        {!loading && !error && data && visibleEvents.length === 0 && (
          <div className="state">
            <p className="state-title">No shows found</p>
            <p>Try a wider radius, different dates, or another city.</p>
          </div>
        )}

        {!error && visibleEvents.length > 0 && (
          <div className={`grid${loading ? ' grid-loading' : ''}`}>
            {visibleEvents.map((event) => (
              <EventCard key={event.id} event={event} onSelect={setSelected} />
            ))}
          </div>
        )}

        {!error && data && totalPages > 1 && (
          <nav className="pager" aria-label="Pages">
            <button
              className="page-btn"
              disabled={currentPage <= 1 || loading}
              onClick={() => pickPage(currentPage - 1)}
              aria-label="Previous page"
            >
              ‹
            </button>
            {pageList(currentPage, totalPages).map((p, i) =>
              p === '…' ? (
                <span key={`gap-${i}`} className="page-gap">
                  …
                </span>
              ) : (
                <button
                  key={p}
                  className={`page-btn${p === currentPage ? ' page-on' : ''}`}
                  disabled={loading}
                  onClick={() => pickPage(p)}
                >
                  {p}
                </button>
              ),
            )}
            <button
              className="page-btn"
              disabled={currentPage >= totalPages || loading}
              onClick={() => pickPage(currentPage + 1)}
              aria-label="Next page"
            >
              ›
            </button>
          </nav>
        )}
      </main>

      <footer className="footer">
        Data by <a href="https://www.jambase.com" target="_blank" rel="noreferrer">JamBase</a>
      </footer>

      {selected && <EventModal event={selected} onClose={() => setSelected(null)} />}
    </div>
  )
}
