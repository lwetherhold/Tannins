import { useEffect } from "react";
import { Link, Navigate, useParams } from "react-router-dom";
import PhotoSlot from "../components/PhotoSlot.jsx";
import { getSpecies, species } from "../data/content.js";
import { assetUrl, photoCaption, speciesPhotos } from "../data/guidePhotos.js";

const sourceHome = {
  "Seriously Fish": "https://www.seriouslyfish.com/",
  PlanetCatfish: "https://www.planetcatfish.com/common/",
  FishBase: "https://www.fishbase.se/search.php",
  "IUCN Red List": "https://www.iucnredlist.org/",
  "r/BettaFish": "https://www.reddit.com/r/bettafish/",
  "r/Goldfish": "https://www.reddit.com/r/Goldfish/",
  "r/PlantedTank": "https://www.reddit.com/r/PlantedTank/",
  "r/Corydoras": "https://www.reddit.com/r/Corydoras/",
  "r/Pleco": "https://www.reddit.com/r/pleco/",
  "r/Boraras": "https://www.reddit.com/r/Boraras/",
  "r/Aquariums": "https://www.reddit.com/r/Aquariums/",
  "r/guppies": "https://www.reddit.com/r/guppies/",
  "r/shrimptank": "https://www.reddit.com/r/shrimptank/",
  "r/AfricanDwarfFrogs": "https://www.reddit.com/r/AfricanDwarfFrogs/",
  "Aquarium Co-Op": "https://www.aquariumcoop.com/blogs/aquarium",
  Aqueon: "https://www.aqueon.com/resources/care-guides",
  Fluval: "https://fluvalaquatics.com/us/care-guides",
  Fishkeeper: "https://www.fishkeeper.co.uk/fish/freshwater",
  "Ornamental Aquatic Trade Association": "https://ornamentalfish.org/what-we-do/advice-information/care-sheets/",
};

export default function SpeciesDetail() {
  const { slug } = useParams();
  const animal = getSpecies(slug);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [slug]);

  if (!animal) return <Navigate to="/guides" replace />;

  const others = species
    .filter((s) => s.slug !== animal.slug)
    .sort((a, b) => a.commonName.localeCompare(b.commonName))
    .slice(0, 4);
  const photos = speciesPhotos(animal.slug);

  return (
    <main className="standalone-guide">
      <div className="standalone-guide-top"><Link className="brand" to="/guides">TANNINS <span>Care guides</span></Link><a href="https://lwetherhold.github.io/Tannins/" className="tiny">Open Tannins</a></div>
      <div className="wrap">
        <p className="tiny"><Link to="/guides">← All care guides</Link> · {animal.group}</p>

        <div className="species-hero">
          <div>
            <div className="kicker">{animal.scientificName}</div>
            <h2>{animal.commonName}</h2>
            <p>{animal.summary}</p>
            <div className="notice">{animal.ethics}</div>
            <div className="stat-row">
              <div className="stat">
                <span className="tiny muted">tank floor</span>
                  <b>{animal.minGal} gal</b>
              </div>
              <div className="stat">
                <span className="tiny muted">temperature</span>
                <b>{animal.temp}</b>
              </div>
              <div className="stat">
                <span className="tiny muted">photos</span>
                <b>
                  {animal.status === "have-dataset"
                    ? "project set"
                    : photos?.hero
                      ? "public sources"
                      : "being collected"}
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
              {!photos?.hero && !photos?.crops?.length && (
                <>
                  <PhotoSlot empty emptyText="photo still needed" />
                  <PhotoSlot empty emptyText="photo still needed" />
                </>
              )}
            </div>
          </div>
        </div>

        <nav className="guide-toc" aria-label="On this page">{[["habitat","Natural range"],["care","Aquarium care"],["diet","Food"],["behavior","Behavior and tank mates"],["identify","Identification"],["sources","Sources and photo credits"]].map(([id,label]) => <a key={id} href={`#${id}`}>{label}</a>)}</nav>

        <section id="habitat" className="card guide-block">
          <h3>Natural range and habitat</h3>
              <p>
                <b>Range.</b> {animal.wild.range}
              </p>
              <p>
                <b>Water.</b> {animal.wild.water}
              </p>
              <p>{animal.wild.notes}</p>
        </section>
        <section id="care" className="card guide-block">
              <h3>Aquarium care</h3>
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
        </section>
        <section id="diet" className="card guide-block">
              <h3>Food</h3>
              <p>{animal.diet}</p>
              {animal.group === "fish" && /frozen|live/i.test(animal.diet) && <p>Some suitable prey foods are also sold freeze-dried. Soak them before feeding and offer small portions alongside a complete staple. <a href="https://www.aqueon.com/articles/how-to-properly-feed-your-fish" target="_blank" rel="noreferrer">Aqueon’s feeding guide</a> recommends soaking dried food or swishing it at the surface to help it sink.</p>}
        </section>
        <section id="behavior" className="card guide-block">
              <h3>Behavior and company</h3>
              <p>{animal.behavior}</p>
              <p>{animal.compatibility}</p>
        </section>
        <section id="identify" className="card guide-block">
              <h3>How to identify it in a photo</h3>
              <p>{animal.visual}</p>
              <p className="tiny muted">
                Compare the animal's shape, markings, and fins in several clear photos. Trade names can cover more than one species, so check the scientific name when you can.
              </p>
        </section>
        <section id="sources" className="card guide-block">
              <h3>References</h3>
              <p>Species profiles, care sheets, and keeper references are listed here. Check the scientific name when trade names are unclear.</p>
              <ul className="sources">
                {animal.sources.filter((src) => src.kind !== "images").map((src) => (
                  <li key={src.name}>
                    {(src.url || sourceHome[src.name]) ? <a href={src.url || sourceHome[src.name]} target="_blank" rel="noreferrer"><b>{src.name}</b></a> : <b>{src.name}</b>}
                    {src.kind ? ` · ${src.kind}` : ""}
                    {src.note ? `: ${src.note}` : ""}
                  </li>
                ))}
              </ul>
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
                        {item.notes ? `: ${item.notes}` : ""}
                      </li>
                    ))}
                  </ul>
                </>
              )}
        </section>

        <section className="section">
          <div className="kicker">other animals</div>
          <div className="grid cards">
            {others.map((s) => (
              <Link className="card clickable" key={s.slug} to={`/guides/${s.slug}`} target="_blank" rel="noreferrer">
                <h3>{s.commonName}</h3>
                <p className="tiny">{s.scientificName}</p>
              </Link>
            ))}
          </div>
        </section>
      </div>
      <footer className="standalone-guide-footer"><Link to="/guides">Browse all Tannins care guides</Link></footer>
    </main>
  );
}
