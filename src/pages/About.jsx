import { Link } from "react-router-dom";
import { allPhotoCredits } from "../data/guidePhotos.js";

export default function About() {
  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">about</div>
        <h2>A care guide with a computer vision spine.</h2>
        <p>
          Tannins is a CS 559 final project idea: identify the animals in an
          aquarium photo, then hand the keeper a guide that matches wild
          habitat and decent husbandry — not the card that came with a
          half-gallon kit.
        </p>

        <section className="section grid three">
          <article className="card">
            <div className="kicker">the name</div>
            <h3>tannins</h3>
            <p>
              Botanicals stain water the color of tea. That gradient — bright at
              the surface, peat at the sand — is the whole look of this site.
              Other names on the table were aquarist, fishkeeper, water change,
              and new tank syndrome.
            </p>
          </article>
          <article className="card">
            <div className="kicker">the fight</div>
            <h3>fish ethics</h3>
            <p>
              People leave shops with a betta, goldfish, or pleco and a tank
              that cannot hold them. We want the wild picture in the same
              place as the identification: sand for corys and frogs, schools
              for tetras, no bowls, no pineapple of death as a personality.
            </p>
          </article>
          <article className="card">
            <div className="kicker">the class</div>
            <h3>not just an app</h3>
            <p>
              The professor wants a vision experiment: input, output, a
              classical method, a deep method, metrics, and an honest writeup.
              The website is how we show that. It is not a substitute for it.
            </p>
          </article>
        </section>

        <section className="card">
          <div className="kicker">what is real in this build</div>
          <h3>Working demo with real photos</h3>
          <ul>
            <li>Pages, tabs, sample scans, and species guides all route.</li>
            <li>
              Upload a photo on Scan to run the live ResNet-18 ONNX model
              (frog vs shrimp). Sample tanks and HOG / YOLO still use staged
              boxes so the flow stays clickable without an upload.
            </li>
            <li>
              Care copy is a draft voice, to be sourced from Seriously Fish,
              PlanetCatfish, keeper subs, and similar.
            </li>
            <li>
              Personal ADF and neo shrimp photos remain the training sets.
              Care-guide, Home, Scan samples, and Microfauna cards use licensed
              online photographs, credited below.
            </li>
          </ul>
        </section>

        <section className="section card">
          <div className="kicker">photo credits</div>
          <h3>Licensed online photographs</h3>
          <p className="tiny">
            These images come from Wikimedia Commons. Each credit lists the
            animal, photographer, license, and source page. Full filenames are
            in <code>public/guides/CREDITS.md</code>.
          </p>
          <ul className="sources">
            {allPhotoCredits().map((item) => (
              <li key={item.file}>
                <b>{item.animal}</b> · {item.caption} · {item.photographer} ·{" "}
                {item.license}
                {" · "}
                <a href={item.sourceUrl} target="_blank" rel="noreferrer">
                  source
                </a>
              </li>
            ))}
          </ul>
        </section>

        <section className="section grid two">
          <article className="card">
            <div className="kicker">input → output</div>
            <h3>The vision problem</h3>
            <p>
              Input: a photograph of an aquarium animal (or a tank that contains
              a few of them). Output: a species label from a small closed set,
              plus a care-guide record. Optional output: bounding boxes if YOLO
              stays in scope.
            </p>
          </article>
          <article className="card">
            <div className="kicker">methods</div>
            <h3>HOG + SVM vs CNN</h3>
            <p>
              Same split, same classes. Compare accuracy and F1, then look at
              the photos that fool each one. YOLO is the leftover from a prior
              frog/shrimp detector — reuse if the labels still fit.
            </p>
          </article>
        </section>

        <div className="row left">
          <Link className="btn" to="/scan">
            Try the scan flow
          </Link>
          <Link className="btn ghost" to="/guides">
            Read a guide
          </Link>
        </div>
      </div>
    </main>
  );
}
