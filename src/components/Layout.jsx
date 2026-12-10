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
              aria-label={link.to === "/microfauna" ? "Microfauna (unavailable)" : undefined}
              className={({ isActive }) => (isActive ? "active" : undefined)}
            >
              {link.to === "/microfauna" && (
                <svg className="nav-lock" viewBox="0 0 16 16" aria-hidden="true">
                  <rect x="3" y="7" width="10" height="8" rx="1.5" />
                  <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
                </svg>
              )}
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
              This site is a prototype. Lab results come from the project
              experiments. Scan runs a trained image model in your browser and
              links its result to a care guide. Guide information is being
              checked against reliable sources.
            </p>
          </div>
          <p className="tiny muted">
            Tannins are plant compounds that can turn aquarium water the color
            of tea. The name reflects the habitats that inspired this project.
          </p>
        </div>
      </footer>
    </div>
  );
}
