import { useState } from 'react'
import { artClass, dayBadge, genreLabel, initials, priceLabel, relativeLabel, timeLabel } from '../format.js'

export default function EventCard({ event, onSelect }) {
  const [imgFailed, setImgFailed] = useState(false)

  const headliner = event.artists.find((a) => a.is_headliner) || event.artists[0]
  const title = headliner?.name || event.name
  const support = event.artists.filter((a) => a !== headliner).map((a) => a.name)
  const { dow, md } = dayBadge(event.start_date)
  const price = priceLabel(event.price_min, event.price_currency)
  const relative = relativeLabel(event.start_date)
  const offSale = event.status !== 'scheduled' && event.status !== 'rescheduled'
  const showImage = event.image && !imgFailed

  return (
    <article
      className={`card${offSale ? ' card-off' : ''}`}
      role="button"
      tabIndex={0}
      aria-label={`${title} at ${event.venue.name}`}
      onClick={() => onSelect(event)}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault()
          onSelect(event)
        }
      }}
    >
      <div className="card-media">
        {showImage ? (
          <img src={event.image} alt="" loading="lazy" onError={() => setImgFailed(true)} />
        ) : (
          <div className={`card-art ${artClass(title)}`}>
            <span>{initials(title)}</span>
          </div>
        )}
        <span className="badge badge-date">
          {dow} · {md}
        </span>
        {price && <span className={`badge badge-price${price === 'FREE' ? ' is-free' : ''}`}>{price}</span>}
        {event.status === 'cancelled' && <span className="badge badge-status">CANCELLED</span>}
        {event.status === 'postponed' && <span className="badge badge-status">POSTPONED</span>}
      </div>

      <div className="card-body">
        <h3 className="card-title">{title}</h3>
        {support.length > 0 && <p className="card-support">with {support.join(', ')}</p>}
        <p className="card-venue">
          <svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true">
            <path
              fill="currentColor"
              d="M12 2a7 7 0 0 0-7 7c0 5.25 7 13 7 13s7-7.75 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"
            />
          </svg>
          {event.venue.name}
          {event.distance_mi != null && <span className="card-dist"> · {event.distance_mi} mi</span>}
        </p>
        <div className="card-foot">
          <span className="card-time">
            {timeLabel(event.start_date)}
            {relative && <em> · {relative}</em>}
          </span>
          <span className="pills">
            {event.genres.slice(0, 2).map((g) => (
              <span key={g} className="pill">
                {genreLabel(g)}
              </span>
            ))}
          </span>
        </div>
      </div>
    </article>
  )
}
