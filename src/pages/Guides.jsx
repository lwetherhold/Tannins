import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import PhotoSlot from "../components/PhotoSlot.jsx";
import { groups, species } from "../data/content.js";
import { assetUrl, speciesPhotos } from "../data/guidePhotos.js";

export default function Guides() {
  const [group, setGroup] = useState("all");
  const [query, setQuery] = useState("");

  const list = useMemo(() => {
    const q = query.trim().toLowerCase();
    return species.filter((s) => {
      const groupOk = group === "all" || s.group === group;
      const text = `${s.commonName} ${s.scientificName} ${s.summary}`.toLowerCase();
      return groupOk && (!q || text.includes(q));
    });
  }, [group, query]);

  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">care library</div>
        <div className="split-head">
          <h2>Guides that argue with the shop tag.</h2>
          <Link className="chip" to="/microfauna">
            pests, food, microfauna →
          </Link>
        </div>
        <p>
          Care guides for the animals we hope the models can name. Copy is
          checked against Seriously Fish, PlanetCatfish, keeper communities,
          and similar — not against a 1-gallon bowl kit.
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
            <Link className="card clickable" key={s.slug} to={`/guides/${s.slug}`}>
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
                {s.status === "have-dataset"
                  ? " · training set in hand"
                  : speciesPhotos(s.slug)?.hero
                    ? " · care photo ready"
                    : " · need public images"}
              </div>
              <h3>{s.commonName}</h3>
              <p className="tiny">{s.scientificName}</p>
              <p>{s.summary}</p>
              <div className="row left">
                <span className="chip quiet">{s.minGal} gal</span>
                <span className="chip quiet">{s.temp}</span>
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
              Seriously Fish, PlanetCatfish, FishBase, IUCN, ADFpedia, shrimp
              keeper forums, r/BettaFish, r/shrimptank, r/Aquariums.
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
              Each guide has a tab for habitat — sand vs gravel, tea-stained vs
              clear, still vs flow — so the tank advice has a reason.
            </p>
          </article>
        </section>
      </div>
    </main>
  );
}
