import { Link } from "react-router-dom";
import PhotoSlot from "../components/PhotoSlot.jsx";
import { microfauna } from "../data/content.js";
import { assetUrl, microfaunaPhotos, photoCaption } from "../data/guidePhotos.js";

export default function Microfauna() {
  return (
    <main className="page microfauna-page">
      <div className="wrap">
        <div className="kicker">microfauna · unavailable</div>
        <h2>Small animals, microbes, and live foods</h2>
        <p>
          These organisms appear in aquariums as hitchhikers, cleanup animals,
          predators, or food. The current models cannot identify them. The
          photos and notes are here for reference while the page is unavailable
          in Scan. Some live foods are also sold frozen or freeze-dried; check
          the food form and size before offering it.
        </p>

        <div
          className="notice microfauna-notice"
          style={{ marginBottom: "1.2rem" }}
        >
          <span className="microfauna-lock" aria-hidden="true">
            🔒
          </span>
          <span>
            Microfauna is not available in the scanner yet. Photos are credited
            to their public sources.
          </span>
        </div>

        <div className="grid cards">
          {[...microfauna]
            .sort((a, b) => a.name.localeCompare(b.name))
            .map((m) => {
              const shot = microfaunaPhotos[m.slug];
              return (
                <article className="card" key={m.slug} id={m.slug}>
                  {shot ? (
                    <PhotoSlot
                      src={assetUrl(shot.file)}
                      alt={shot.alt}
                      caption={photoCaption(shot)}
                      objectPosition={shot.objectPosition || undefined}
                    />
                  ) : (
                    <PhotoSlot empty emptyText="no licensed photo found yet" />
                  )}
                  <div className="kicker" style={{ marginTop: "0.85rem" }}>
                    {m.role}
                  </div>
                  <h3>{m.name}</h3>
                  <p className="tiny">{m.latin}</p>
                  <p>{m.blurb}</p>
                  {m.warning && (
                    <p className="microfauna-warning">
                      <strong>Handling note:</strong> {m.warning}{" "}
                      <a
                        href={m.warningSource}
                        target="_blank"
                        rel="noreferrer"
                      >
                        Source
                      </a>
                    </p>
                  )}
                  <span className="chip quiet tag-need">
                    dataset: {m.dataset}
                  </span>
                </article>
              );
            })}
        </div>

        <section className="section card">
          <div className="kicker">dataset status</div>
          <h3>These groups are not in the models.</h3>
          <p>
            The project models cover fish, Neocaridina shrimp, and African
            dwarf frogs. Labeled public photos of animals such as ramshorn
            snails and scuds would be needed before they could be considered
            for Scan. Until then, this page is a reference.
          </p>
          <Link className="btn tiny" to="/lab">
            See dataset status
          </Link>
        </section>
      </div>
    </main>
  );
}
