import { useEffect, useState } from 'react'
import { artClass, dayBadge, doorsLabel, fullDateLabel, genreLabel, initials, priceLabel } from '../format.js'

export default function EventModal({ event, onClose }) {
  const [imgFailed, setImgFailed] = useState(false)

  useEffect(() => {
    const onKey = (e) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    document.body.style.overflow = 'hidden'
    return () => {
      window.removeEventListener('keydown', onKey)
      document.body.style.overflow = ''
    }
  }, [onClose])

  const headliner = event.artists.find((a) => a.is_headliner) || event.artists[0]
  const title = headliner?.name || event.name
  const { dow, md } = dayBadge(event.start_date)
  const price = priceLabel(event.price_min, event.price_currency)
  const showImage = event.image && !imgFailed

  const { venue } = event
  const addressLine = [venue.street, venue.city, venue.region].filter(Boolean).join(', ')
  const mapsQuery =
    venue.lat != null && venue.lng != null
      ? `${venue.lat},${venue.lng}`
      : `${venue.name} ${addressLine}`
  const mapsUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(mapsQuery)}`

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onClick={(e) => e.stopPropagation()}
      >
        <button className="modal-close" onClick={onClose} aria-label="Close">
          ✕
        </button>

        <div className="modal-media">
          {showImage ? (
            <img src={event.image} alt="" onError={() => setImgFailed(true)} />
          ) : (
            <div className={`card-art ${artClass(title)}`}>
              <span>{initials(title)}</span>
            </div>
          )}
          <span className="badge badge-date">
            {dow} · {md}
          </span>
          {event.status === 'cancelled' && <span className="badge badge-status">CANCELLED</span>}
          {event.status === 'postponed' && <span className="badge badge-status">POSTPONED</span>}
        </div>

        <div className="modal-body">
          <h2>{event.name}</h2>
          <p className="modal-when">
            {fullDateLabel(event.start_date)}
            {event.door_time && <span className="modal-doors"> · doors {doorsLabel(event.door_time)}</span>}
          </p>

          {event.genres.length > 0 && (
            <div className="pills modal-pills">
              {event.genres.map((g) => (
                <span key={g} className="pill">
                  {genreLabel(g)}
                </span>
              ))}
            </div>
          )}

          {event.artists.length > 0 && (
            <section>
              <h4>Lineup</h4>
              <ul className="lineup">
                {event.artists.map((a) => (
                  <li key={a.name}>
                    <span>{a.name}</span>
                    {a.is_headliner && <span className="tag-headliner">headliner</span>}
                  </li>
                ))}
              </ul>
            </section>
          )}

          <section>
            <h4>Venue</h4>
            <p className="modal-venue">
              <strong>{venue.name}</strong>
              {addressLine && <span> — {addressLine}</span>}
              {event.distance_mi != null && (
                <span className="card-dist"> · {event.distance_mi} mi away</span>
              )}
            </p>
          </section>

          <div className="modal-actions">
            {event.ticket_url && event.status !== 'cancelled' && (
              <a className="btn btn-primary" href={event.ticket_url} target="_blank" rel="noreferrer">
                {price && price !== 'FREE' ? `Tickets from ${price.replace('+', '')}` : 'Get tickets'} ↗
              </a>
            )}
            <a className="btn btn-ghost" href={mapsUrl} target="_blank" rel="noreferrer">
              Directions ↗
            </a>
            {event.url && (
              <a className="btn btn-ghost" href={event.url} target="_blank" rel="noreferrer">
                JamBase ↗
              </a>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
