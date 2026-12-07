import { useState } from "react";
import { Link, Navigate, useParams } from "react-router-dom";
import PhotoSlot from "../components/PhotoSlot.jsx";
import { getSpecies, species } from "../data/content.js";
import { assetUrl, photoCaption, speciesPhotos } from "../data/guidePhotos.js";

const tabs = [
  { id: "wild", label: "In the wild" },
  { id: "tank", label: "In your tank" },
  { id: "diet", label: "Diet" },
  { id: "mates", label: "Tank mates" },
  { id: "model", label: "For the model" },
  { id: "sources", label: "Sources" },
];

export default function SpeciesDetail() {
  const { slug } = useParams();
  const animal = getSpecies(slug);
  const [tab, setTab] = useState("wild");

  if (!animal) return <Navigate to="/guides" replace />;

  const others = species.filter((s) => s.slug !== animal.slug).slice(0, 4);
  const photos = speciesPhotos(animal.slug);

  return (
    <main className="page">
      <div className="wrap">
        <p className="tiny">
          <Link to="/guides">Care guides</Link> · {animal.group}
        </p>

        <div className="species-hero">
          <div>
            <div className="kicker">{animal.scientificName}</div>
            <h2>{animal.commonName}</h2>
            <p>{animal.summary}</p>
            <div className="notice">{animal.ethics}</div>
            <div className="stat-row">
              <div className="stat">
                <span className="tiny muted">tank floor</span>
                <b>{animal.minGal}</b>
              </div>
              <div className="stat">
                <span className="tiny muted">temperature</span>
                <b>{animal.temp}</b>
              </div>
              <div className="stat">
                <span className="tiny muted">images</span>
                <b>
                  {animal.status === "have-dataset"
                    ? "ours"
                    : photos?.hero
                      ? "care set"
                      : "todo"}
                </b>
              </div>
            </div>
            <div className="row left">
              <Link className="btn" to="/scan">
                Try this in scan
              </Link>
              <Link className="btn ghost" to="/lab">
                Dataset notes
              </Link>
            </div>
          </div>
          <div>
            <PhotoSlot
              src={assetUrl(photos?.hero?.file)}
              alt={photos?.hero?.alt || animal.commonName}
              objectPosition={photos?.hero?.objectPosition}
              variant={animal.art}
              empty={!photos?.hero}
              emptyText="waiting on a public photo set"
              caption={photos?.hero ? photoCaption(photos.hero) : "photo still needed"}
            />
            <div className="grid crops" style={{ marginTop: "0.8rem" }}>
              {(photos?.crops || []).map((crop) => (
                <PhotoSlot
                  key={crop.file}
                  src={assetUrl(crop.file)}
                  alt={crop.alt}
                  objectPosition={crop.objectPosition}
                  caption={photoCaption(crop)}
                />
              ))}
              {!photos?.crops?.length && (
                <>
                  <PhotoSlot empty emptyText="photo still needed" />
                  <PhotoSlot empty emptyText="photo still needed" />
                </>
              )}
            </div>
          </div>
        </div>

        <div className="tabs">
          {tabs.map((t) => (
            <button
              key={t.id}
              className={`chip ${tab === t.id ? "active" : ""}`}
              onClick={() => setTab(t.id)}
            >
              {t.label}
            </button>
          ))}
        </div>

        <section className="card guide-block">
          {tab === "wild" && (
            <>
              <h3>Where they actually live</h3>
              <p>
                <b>Range.</b> {animal.wild.range}
              </p>
              <p>
                <b>Water.</b> {animal.wild.water}
              </p>
              <p>{animal.wild.notes}</p>
            </>
          )}
          {tab === "tank" && (
            <>
              <h3>What that means in glass</h3>
              <p>
                <b>Volume.</b> {animal.tank.volume}
              </p>
              <p>
                <b>Temp.</b> {animal.tank.temp}
              </p>
              <p>
                <b>Water.</b> {animal.tank.params}
              </p>
              <p>
                <b>Scape.</b> {animal.tank.scape}
              </p>
              <p>{animal.tank.extras}</p>
            </>
          )}
          {tab === "diet" && (
            <>
              <h3>Food</h3>
              <p>{animal.diet}</p>
            </>
          )}
          {tab === "mates" && (
            <>
              <h3>Behavior and company</h3>
              <p>{animal.behavior}</p>
              <p>{animal.compatibility}</p>
            </>
          )}
          {tab === "model" && (
            <>
              <h3>What the camera has to deal with</h3>
              <p>{animal.visual}</p>
              <p className="tiny muted">
                This tab is for the CS 559 writeup: where classes collide, what
                camouflage looks like in tannin-stained water, and which photos
                we still need.
              </p>
            </>
          )}
          {tab === "sources" && (
            <>
              <h3>Where the care should be checked</h3>
              <ul className="sources">
                {animal.sources.map((src) => (
                  <li key={src.name}>
                    <b>{src.name}</b> · {src.kind}
                    {src.note ? ` — ${src.note}` : ""}
                  </li>
                ))}
              </ul>
              <p className="tiny muted">
                Links stay off until we verify the exact pages. Nothing here is
                scraped from a pet shop.
              </p>
              {photos && (
                <>
                  <h3>Photo credits</h3>
                  <ul className="sources">
                    {[photos.hero, ...photos.crops].map((item) => (
                      <li key={item.file}>
                        <b>{item.caption}</b> · {item.photographer} · {item.license}
                        {" · "}
                        <a href={item.sourceUrl} target="_blank" rel="noreferrer">
                          source
                        </a>
                        {item.notes ? ` — ${item.notes}` : ""}
                      </li>
                    ))}
                  </ul>
                </>
              )}
            </>
          )}
        </section>

        <section className="section">
          <div className="kicker">other animals</div>
          <div className="grid cards">
            {others.map((s) => (
              <Link className="card clickable" key={s.slug} to={`/guides/${s.slug}`}>
                <h3>{s.commonName}</h3>
                <p className="tiny">{s.scientificName}</p>
              </Link>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}
