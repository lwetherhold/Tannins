import { Link } from "react-router-dom";
import { allPhotoCredits } from "../data/guidePhotos.js";

export default function About() {
  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">about</div>
        <h2>Animal identification and practical care guides</h2>
        <p>
          Tannins is a CS 559 project that identifies animals in aquarium
          photos and connects them to care guides based on natural habitat and
          sound husbandry.
        </p>

        <section className="section grid three">
          <article className="card">
            <div className="kicker">the name</div>
            <h3>tannins</h3>
            <p>
              Tannins from leaves and other botanicals can turn water the color
              of tea. That look inspired the name and the site’s colors.
            </p>
          </article>
          <article className="card">
            <div className="kicker">the fight</div>
            <h3>fish ethics</h3>
            <p>
              Some fish are sold with tanks that are too small for them. We
              pair identification with guidance on space, substrate, groups,
              and other needs that support healthy animals.
            </p>
          </article>
          <article className="card">
            <div className="kicker">the class</div>
            <h3>not just an app</h3>
            <p>
              The project evaluates computer vision methods using the same
              data split, reports their metrics, and documents the results.
              This site presents the experiment and its demo.
            </p>
          </article>
        </section>

        <section className="card">
          <div className="kicker">what is real in this build</div>
          <h3>Working demo with real photos</h3>
          <ul>
            <li>Pages, tabs, sample scans, and species guides all route.</li>
            <li>
              Upload a photo on Scan to run the ResNet-18 model in ONNX (Open
              Neural Network Exchange) format in the browser (frog vs shrimp).
              Sample tanks use staged boxes. The Histogram of Oriented
              Gradients (HOG) and support vector machine (SVM) baseline, the
              convolutional neural network (CNN), and You Only Look Once
              (YOLO) examples are shown with staged results.
            </li>
            <li>
              Care guides are being checked against sources such as Seriously
              Fish, PlanetCatfish, and experienced keeper communities.
            </li>
            <li>
              Personal African dwarf frog (ADF) and Neocaridina shrimp photos
              remain the training sets.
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
              Both methods use the same split and classes. We compare accuracy
              and F1, then review photos each model misclassifies. YOLO is an
              earlier frog and shrimp detector retained for reference.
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
