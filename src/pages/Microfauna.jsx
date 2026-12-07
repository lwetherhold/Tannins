import { Link } from "react-router-dom";
import PhotoSlot from "../components/PhotoSlot.jsx";
import { microfauna } from "../data/content.js";
import { assetUrl, microfaunaPhotos, photoCaption } from "../data/guidePhotos.js";

export default function Microfauna() {
  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">pests, food, the tiny stuff</div>
        <h2>Scuds, snails, worms, specks.</h2>
        <p>
          It would be funny — and useful — to scan a pinch of detritus and get
          “those are copepods, you are fine.” Public image sets for this are
          scarce. Besides shrimp and African dwarf frogs, we are not collecting
          a new private dataset for every hitchhiker. This page is the parking
          lot for classes we may have to drop.
        </p>

        <div className="notice" style={{ marginBottom: "1.2rem" }}>
          Scanner for microfauna is not in the prototype. Cards below use
          licensed online photos so the animals are visible.
        </div>

        <div className="grid cards">
          {microfauna.map((m) => {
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
                <span className="chip quiet tag-need">dataset: {m.dataset}</span>
              </article>
            );
          })}
        </div>

        <section className="section card">
          <div className="kicker">scope check</div>
          <h3>Keep this as a wish list unless a dataset appears.</h3>
          <p>
            The graded project can stand on fish + neo shrimp + ADF. Tiny
            pests are easy to love and hard to label. If a public set shows up
            for ramshorns or scuds, they can join the scan page. If not, they
            stay educational copy.
          </p>
          <Link className="btn tiny" to="/lab">
            See dataset status
          </Link>
        </section>
      </div>
    </main>
  );
}
