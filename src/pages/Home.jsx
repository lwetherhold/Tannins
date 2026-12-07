import { Link } from "react-router-dom";
import PhotoSlot from "../components/PhotoSlot.jsx";
import { species } from "../data/content.js";
import {
  assetUrl,
  homeCommunityPhoto,
  photoCaption,
  speciesPhotos,
} from "../data/guidePhotos.js";

export default function Home() {
  return (
    <main className="page">
      <section className="hero wrap">
        <div className="eyebrow">CS 559 · fish ethics · blackwater</div>
        <h1>tannins</h1>
        <p className="lede">
          Drop in a tank photo. See which animals the models think are in the
          water. Then read a care guide that does not come from a chain pet
          shop.
        </p>
        <div className="row">
          <Link className="btn" to="/scan">
            Identify a photo
          </Link>
          <Link className="btn ghost" to="/guides">
            Browse care guides
          </Link>
        </div>
        <div className="row" style={{ marginTop: "1.1rem" }}>
          {species.map((s) => (
            <Link className="chip" key={s.slug} to={`/guides/${s.slug}`}>
              {s.commonName}
            </Link>
          ))}
        </div>
      </section>

      <div className="wrap">
        <div className="bento">
          <PhotoSlot
            src={assetUrl(homeCommunityPhoto.file)}
            alt={homeCommunityPhoto.alt}
            objectPosition={homeCommunityPhoto.objectPosition}
            caption={photoCaption(homeCommunityPhoto)}
          />
          <PhotoSlot
            src={assetUrl(speciesPhotos("neocaridina").hero.file)}
            alt={speciesPhotos("neocaridina").hero.alt}
            objectPosition={speciesPhotos("neocaridina").hero.objectPosition}
            caption={photoCaption(speciesPhotos("neocaridina").hero)}
          />
          <PhotoSlot
            src={assetUrl(speciesPhotos("african-dwarf-frog").hero.file)}
            alt={speciesPhotos("african-dwarf-frog").hero.alt}
            objectPosition={speciesPhotos("african-dwarf-frog").hero.objectPosition}
            caption={photoCaption(speciesPhotos("african-dwarf-frog").hero)}
          />
          <PhotoSlot
            src={assetUrl(speciesPhotos("betta").hero.file)}
            alt={speciesPhotos("betta").hero.alt}
            objectPosition={speciesPhotos("betta").hero.objectPosition}
            caption={photoCaption(speciesPhotos("betta").hero)}
          />
          <PhotoSlot
            src={assetUrl(speciesPhotos("chili-rasbora").hero.file)}
            alt={speciesPhotos("chili-rasbora").hero.alt}
            objectPosition={speciesPhotos("chili-rasbora").hero.objectPosition}
            caption={photoCaption(speciesPhotos("chili-rasbora").hero)}
          />
          <PhotoSlot
            src={assetUrl(speciesPhotos("neon-tetra").hero.file)}
            alt={speciesPhotos("neon-tetra").hero.alt}
            objectPosition={speciesPhotos("neon-tetra").hero.objectPosition}
            caption={photoCaption(speciesPhotos("neon-tetra").hero)}
          />
        </div>

        <section className="section">
          <div className="kicker">how a visit works</div>
          <h2>Photo in. Care out.</h2>
          <div className="grid three steps">
            <article className="card">
              <h3>Look at a picture</h3>
              <p>
                Upload a photo or click one of the sample tanks. The prototype
                is built for one frame, not a live camera yet.
              </p>
            </article>
            <article className="card">
              <h3>Compare methods</h3>
              <p>
                Toggle HOG + SVM, a CNN, or YOLO. The research question is
                which one actually sees shrimp, frogs, and fish in stained
                water.
              </p>
            </article>
            <article className="card">
              <h3>Open the honest guide</h3>
              <p>
                Habitat, tank size, diet, tank mates, and sources. Bettas do
                not live in bowls. Goldfish are carp. Frogs need sand.
              </p>
            </article>
          </div>
        </section>

        <section className="section">
          <div className="split-head">
            <div>
              <div className="kicker">what we will try to recognize</div>
              <h2>Fish, dwarf shrimp, frogs.</h2>
            </div>
            <Link className="btn tiny ghost" to="/guides">
              All guides
            </Link>
          </div>
          <div className="grid cards">
            {species
              .filter((s) =>
                [
                  "betta",
                  "goldfish",
                  "neon-tetra",
                  "panda-cory",
                  "chili-rasbora",
                  "bristlenose",
                  "neocaridina",
                  "african-dwarf-frog",
                ].includes(s.slug),
              )
              .map((s) => (
              <Link className="card clickable" key={s.slug} to={`/guides/${s.slug}`}>
                <PhotoSlot
                  src={assetUrl(speciesPhotos(s.slug)?.hero.file)}
                  alt={speciesPhotos(s.slug)?.hero.alt || s.commonName}
                  objectPosition={speciesPhotos(s.slug)?.hero.objectPosition}
                  variant={s.art}
                  empty={!speciesPhotos(s.slug)?.hero}
                  emptyText="photo still needed"
                />
                <div className="kicker" style={{ marginTop: "0.8rem" }}>
                  {s.group}
                </div>
                <h3>{s.commonName}</h3>
                <p className="tiny">{s.scientificName}</p>
              </Link>
            ))}
          </div>
        </section>

        <section className="section grid two">
          <article className="card">
            <div className="kicker">why this exists</div>
            <h2>People get fed awful info at the register.</h2>
            <p>
              A betta, a goldfish, or a pleco goes home in a tiny tank with
              rainbow gravel, fake plants, and the pineapple of death. Tannins
              is supposed to answer “what is this animal” and then “what does
              it actually need,” including what the water looks like where it
              comes from.
            </p>
            <Link className="btn tiny" to="/about">
              Read the ethics page
            </Link>
          </article>
          <article className="card">
            <div className="kicker">CS 559</div>
            <h2>The experiment sits in the lab.</h2>
            <p>
              Classical vs deep models, confusion matrices, failure cases.
              The website is the demo. The graded work is the comparison.
            </p>
            <Link className="btn tiny ghost" to="/lab">
              Open the lab
            </Link>
          </article>
        </section>
      </div>
    </main>
  );
}
