import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import PhotoSlot from "../components/PhotoSlot.jsx";
import { groups, species } from "../data/content.js";
import { assetUrl, speciesPhotos } from "../data/guidePhotos.js";

export default function Guides() {
  const [group, setGroup] = useState("all");
  const [query, setQuery] = useState("");
  const [headline, setHeadline] = useState(0);

  useEffect(() => {
    const timer = window.setInterval(() => setHeadline((current) => (current + 1) % 2), 3600);
    return () => window.clearInterval(timer);
  }, []);

  const list = useMemo(() => {
    const q = query.trim().toLowerCase();
    return species.filter((s) => {
      const groupOk = group === "all" || s.group === group;
      const text = `${s.commonName} ${s.scientificName} ${s.summary}`.toLowerCase();
      return groupOk && (!q || text.includes(q));
    }).sort((a, b) => a.commonName.localeCompare(b.commonName));
  }, [group, query]);

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">care library</div>
        <div className="split-head">
          <h2 className="guides-headline">Guides <span key={headline} className="guides-headline-cycle">{headline === 0 ? "your pet store hates." : "for ethical fishkeepers."}</span></h2>
          <Link className="chip" to="/microfauna">
            pests, food, microfauna →
          </Link>
        </div>
        <p>
          Practical care guides checked against specialist references and experienced keepers. We use sources such as Seriously Fish and PlanetCatfish, not shop labels.
        </p>

        <input
          className="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search betta, shrimp, frog…"
        />

        <div className="tabs">
          {groups.map((g) => (
            <button
              key={g.id}
              className={`chip ${group === g.id ? "active" : ""}`}
              onClick={() => setGroup(g.id)}
            >
              {g.label}
            </button>
          ))}
        </div>

        <div className="grid cards">
          {list.map((s) => (
            <Link className="card clickable" key={s.slug} to={`/guides/${s.slug}`} target="_blank" rel="noreferrer">
              <PhotoSlot
                src={assetUrl(speciesPhotos(s.slug)?.hero.file)}
                alt={speciesPhotos(s.slug)?.hero.alt || s.commonName}
                objectPosition={speciesPhotos(s.slug)?.hero.objectPosition}
                variant={s.art}
                empty={!speciesPhotos(s.slug)?.hero}
                emptyText="photo still needed"
              />
              <div className="kicker" style={{ marginTop: "0.85rem" }}>
                {s.group}
                {!speciesPhotos(s.slug)?.hero && " · need public images"}
              </div>
              <h3>{s.commonName}</h3>
              <p className="tiny"><i>{s.scientificName}</i></p>
              <p>{s.summary}</p>
              <div className="row left">
                <span className="chip quiet">{s.minGal} gal</span>
                <span className="chip quiet" aria-label={`Group size: ${s.individuals} individuals`}>
                  {s.individuals}
                </span>
                <span className="chip quiet">{s.sizeIn} in</span>
                <span className="chip quiet">{s.temp}</span>
                <span className="chip quiet">{s.dietTag}</span>
                {(s.tankmates || []).map((tag) => <span key={tag} className="chip quiet">{tag}</span>)}
                <span className={`chip quiet difficulty-tag difficulty-${s.difficulty.toLowerCase()}`}>
                  {s.difficulty}
                </span>
              </div>
            </Link>
          ))}
        </div>

        {list.length === 0 && (
          <div className="card" style={{ marginTop: "1rem" }}>
            Nothing in this filter. Try another group, or clear the search.
          </div>
        )}

        <section className="section grid three">
          <article className="card">
            <div className="kicker">sources we want</div>
            <h3>Ethical writeups</h3>
            <p className="tiny">
              Seriously Fish, PlanetCatfish, FishBase, conservation records, and experienced keepers.
            </p>
          </article>
          <article className="card">
            <div className="kicker">sources we skip</div>
            <h3>Shop care cards</h3>
            <p className="tiny">
              Chain pet stores, bowl kits, “this pleco stays small,” and
              anything that treats livestock as décor.
            </p>
          </article>
          <article className="card">
            <div className="kicker">also</div>
            <h3>Wild water first</h3>
            <p className="tiny">
              Each guide connects aquarium choices to the animal's habitat, including water movement, cover, and substrate.
            </p>
          </article>
        </section>
      </div>
    </main>
  );
}
