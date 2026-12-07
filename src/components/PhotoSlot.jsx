import TankArt from "./TankArt.jsx";

function assetUrl(src) {
  if (!src) return "";
  if (/^https?:\/\//.test(src) || src.startsWith("blob:") || src.startsWith("data:")) return src;
  const base = import.meta.env.BASE_URL || "/";
  return `${base}${src.replace(/^\//, "")}`;
}

export default function PhotoSlot({
  src,
  alt = "",
  variant,
  caption,
  empty = false,
  emptyText = "photo still needed",
  className = "",
}) {
  const showPhoto = Boolean(src) && !empty;

  return (
    <figure className={`photo-slot ${className}`}>
      <div className={`photo-frame ${empty && !showPhoto ? "empty" : ""}`}>
        {showPhoto ? (
          <img src={assetUrl(src)} alt={alt} loading="lazy" />
        ) : empty ? (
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
