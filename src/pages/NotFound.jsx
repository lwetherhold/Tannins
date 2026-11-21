import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <main className="page">
      <div className="wrap" style={{ textAlign: "center", paddingTop: "4rem" }}>
        <div className="eyebrow">404</div>
        <h2>this one swam behind the wood.</h2>
        <p>No page at this address. Back to the surface.</p>
        <Link className="btn" to="/">
          Return home
        </Link>
      </div>
    </main>
  );
}
