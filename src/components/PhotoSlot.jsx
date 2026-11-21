import TankArt from "./TankArt.jsx";

export default function PhotoSlot({
  variant,
  caption,
  empty = false,
  emptyText = "photo still needed",
  className = "",
}) {
  return (
    <figure className={`photo-slot ${className}`}>
      <div className={`photo-frame ${empty ? "empty" : ""}`}>
        {empty ? (
          <div className="empty-label">
            <div className="kicker">placeholder</div>
            {emptyText}
          </div>
        ) : (
          <TankArt variant={variant} />
        )}
      </div>
      {caption ? <figcaption>{caption}</figcaption> : null}
    </figure>
  );
}
