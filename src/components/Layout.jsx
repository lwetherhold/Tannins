import { useMemo } from "react";
import { NavLink, Outlet } from "react-router-dom";
import FrogMark from "./FrogMark.jsx";

const links = [
  { to: "/scan", label: "Scan" },
  { to: "/guides", label: "Care guides" },
  { to: "/microfauna", label: "Microfauna" },
  { to: "/lab", label: "Lab" },
  { to: "/submit", label: "Submit" },
  { to: "/checkin", label: "Check-in" },
  { to: "/about", label: "About" },
  { to: "/label", label: "Label" },
];

function Scene() {
  const bits = useMemo(
    () =>
      Array.from({ length: 18 }, (_, i) => ({
        left: `${(i * 53) % 100}%`,
        size: 3 + (i % 6),
        delay: `${(i * 0.7) % 11}s`,
        duration: `${14 + (i % 9)}s`,
        leaf: i % 4 === 0,
      })),
    []
  );

  return (
    <div className="scene" aria-hidden="true">
      {bits.map((bit, i) =>
        bit.leaf ? (
          <span
            key={i}
            className="leaf-bit"
            style={{
              left: bit.left,
              animationDelay: bit.delay,
              animationDuration: bit.duration,
            }}
          />
        ) : (
          <span
            key={i}
            className="particle"
            style={{
              left: bit.left,
              width: bit.size,
              height: bit.size,
              animationDelay: bit.delay,
              animationDuration: bit.duration,
            }}
          />
        )
      )}
    </div>
  );
}

export default function Layout() {
  return (
    <div className="app">
      <Scene />
      <header className="nav">
        <NavLink to="/" className="brand">
          <FrogMark className="brand-mark" />
          <span className="wordmark">tannins</span>
        </NavLink>
        <nav className="nav-links">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) => (isActive ? "active" : undefined)}
            >
              {link.label}
            </NavLink>
          ))}
        </nav>
      </header>
      <Outlet />
      <footer className="footer">
        <div className="wrap footer-grid">
          <div>
            <div className="wordmark">tannins</div>
            <p className="tiny">
              This site is still a prototype, but the Lab numbers come from real
              experiments. Scan runs a trained image model in your browser and sends
              you to a care guide page. The care writing is a draft and will be
              checked against good sources later.
            </p>
          </div>
          <p className="tiny muted">
            Named for the tea-stained water that botanicals leave behind.
            <br />
            Whether you call yourself aquarist, aquascaper, or fishkeeper, fix your
            new tank syndrome with Tannins today! Your knowledge deserves a water
            change, too!
          </p>
        </div>
      </footer>
    </div>
  );
}
