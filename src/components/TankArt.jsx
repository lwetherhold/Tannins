import { FrogGlyph } from "./FrogMark.jsx";

const scenes = {
  betta: {
    body: (
      <>
        <path
          d="M118 132c38-28 96-18 132 8 18 14 8 42-18 46-42 6-84-8-114-28z"
          fill="#c45a3a"
        />
        <path
          d="M250 140c40 6 86 48 70 78-28 18-70-8-92-38-8-12-4-28 22-40z"
          fill="#8b2e22"
          opacity=".9"
        />
        <path d="M108 138c-28-8-48 18-28 32 22 4 40-10 28-32z" fill="#6a1f16" />
        <circle cx="232" cy="146" r="4" fill="#1a0906" />
      </>
    ),
  },
  goldfish: {
    body: (
      <>
        <ellipse cx="210" cy="150" rx="58" ry="36" fill="#e07a32" />
        <path d="M268 150c36 10 58 42 28 58-40-4-58-28-64-50z" fill="#c45a1e" />
        <path d="M268 148c32-18 54-8 42 18-18 4-34-6-42-18z" fill="#f0a056" />
        <ellipse cx="188" cy="142" rx="7" ry="5" fill="#1a0906" />
      </>
    ),
  },
  tetra: {
    body: (
      <>
        <ellipse cx="150" cy="118" rx="22" ry="8" fill="#3aa0b4" />
        <rect x="150" y="116" width="16" height="4" rx="2" fill="#d4453a" />
        <ellipse cx="210" cy="138" rx="20" ry="7" fill="#2f8ea0" />
        <rect x="210" y="136" width="14" height="4" rx="2" fill="#d4453a" />
        <ellipse cx="176" cy="156" rx="18" ry="7" fill="#3aa0b4" />
        <rect x="176" y="154" width="13" height="4" rx="2" fill="#d4453a" />
        <ellipse cx="248" cy="124" rx="16" ry="6" fill="#2c7f90" />
      </>
    ),
  },
  cory: {
    body: (
      <>
        <ellipse cx="200" cy="188" rx="42" ry="16" fill="#efe6d4" />
        <ellipse cx="168" cy="184" rx="10" ry="8" fill="#efe6d4" />
        <circle cx="172" cy="180" r="6" fill="#1a0906" />
        <path d="M158 186c-16 8-22 18-8 18" stroke="#d7c4a4" strokeWidth="3" fill="none" />
        <rect x="196" y="174" width="10" height="14" rx="3" fill="#1a0906" />
        <circle cx="228" cy="188" r="7" fill="#1a0906" />
      </>
    ),
  },
  chili: {
    body: (
      <>
        <ellipse cx="168" cy="130" rx="10" ry="4" fill="#c62828" />
        <ellipse cx="198" cy="148" rx="11" ry="4" fill="#b71c1c" />
        <ellipse cx="230" cy="136" rx="9" ry="3.5" fill="#c62828" />
        <ellipse cx="184" cy="168" rx="8" ry="3" fill="#a31818" />
        <ellipse cx="250" cy="160" rx="10" ry="3.5" fill="#c62828" />
      </>
    ),
  },
  pleco: {
    body: (
      <>
        <ellipse cx="206" cy="176" rx="50" ry="16" fill="#6a4a32" />
        <ellipse cx="164" cy="178" rx="16" ry="10" fill="#5a3c28" />
        <path d="M156 184c18 10 70 12 96-4" stroke="#3a2418" strokeWidth="3" fill="none" />
      </>
    ),
  },
  danio: {
    body: (
      <>
        <ellipse cx="168" cy="128" rx="28" ry="9" fill="#d8c48a" />
        <rect x="148" y="124" width="40" height="3" rx="1" fill="#1a0906" />
        <rect x="150" y="130" width="36" height="2.5" rx="1" fill="#1a0906" />
        <ellipse cx="230" cy="150" rx="26" ry="8" fill="#cbb87a" />
        <rect x="212" y="146" width="36" height="3" rx="1" fill="#1a0906" />
        <rect x="214" y="152" width="32" height="2.5" rx="1" fill="#1a0906" />
        <ellipse cx="198" cy="176" rx="24" ry="7" fill="#d8c48a" />
        <rect x="182" y="173" width="32" height="2.5" rx="1" fill="#1a0906" />
      </>
    ),
  },
  molly: {
    body: (
      <>
        <ellipse cx="200" cy="150" rx="42" ry="22" fill="#3a3a48" />
        <path d="M242 150c36 4 52 36 22 48-34-2-48-24-52-44z" fill="#2a2a36" />
        <path d="M242 148c28-22 50-10 40 16-16 2-30-6-40-16z" fill="#4a4a5a" />
        <ellipse cx="178" cy="144" rx="5" ry="4" fill="#efe6d4" />
        <circle cx="176" cy="144" r="2" fill="#1a0906" />
      </>
    ),
  },
  guppy: {
    body: (
      <>
        <ellipse cx="176" cy="148" rx="22" ry="10" fill="#c45a8a" />
        <path
          d="M198 148c40-18 70 4 62 34-28 10-54-8-62-34z"
          fill="#5a9ad4"
          opacity=".95"
        />
        <path d="M198 150c36 16 58 8 48-12" fill="#e8c44a" opacity=".85" />
        <circle cx="164" cy="144" r="2.5" fill="#1a0906" />
        <ellipse cx="240" cy="176" rx="14" ry="6" fill="#d08ab0" />
      </>
    ),
  },
  kuhli: {
    body: (
      <>
        <path
          d="M90 190c40-28 90-40 140-28 40 10 80 8 110 22"
          stroke="#6a3a18"
          strokeWidth="14"
          strokeLinecap="round"
          fill="none"
        />
        <path
          d="M110 188c20-4 40 2 50 8M160 176c18 0 34 8 44 14M220 178c16 4 30 10 40 16"
          stroke="#efe6d4"
          strokeWidth="5"
          strokeLinecap="round"
          fill="none"
          opacity=".85"
        />
        <circle cx="96" cy="186" r="3" fill="#1a0906" />
      </>
    ),
  },
  shrimp: {
    body: (
      <>
        <path
          d="M146 168c18-18 42-10 54 6 8 12 6 28-8 34-22 4-46-10-46-40z"
          fill="#d94a4a"
        />
        <path d="M198 176c18 2 28 16 18 28" stroke="#d94a4a" strokeWidth="5" fill="none" />
        <path d="M140 160c-16-16-8-28 6-22" stroke="#f0d0c8" strokeWidth="2" fill="none" />
        <path
          d="M220 150c22-8 48 4 58 22 4 10-6 16-16 10-18-8-34-16-42-32z"
          fill="#3a88c8"
        />
        <path
          d="M120 190c14-6 28 8 22 20-12 4-28-6-22-20z"
          fill="#f0c43a"
        />
      </>
    ),
  },
  frog: {
    body: <FrogGlyph />,
  },
  community: {
    body: (
      <>
        <ellipse cx="150" cy="120" rx="10" ry="4" fill="#c62828" />
        <ellipse cx="186" cy="132" rx="11" ry="4" fill="#b71c1c" />
        <ellipse cx="230" cy="118" rx="9" ry="3.5" fill="#c62828" />
        <path
          d="M250 168c12-8 26-4 32 8 2 8-6 14-14 10-12-4-20-10-18-18z"
          fill="#d94a4a"
        />
        <ellipse cx="168" cy="190" rx="28" ry="11" fill="#efe6d4" />
        <circle cx="152" cy="186" r="5" fill="#1a0906" />
      </>
    ),
  },
  empty: { body: null },
};

function WoodAndPlants() {
  return (
    <>
      <path
        d="M40 210c40-70 70-90 90-70 16 18-8 40 8 62 20 20 80 8 120 22 40 14 70 8 110 18v48H40z"
        fill="#3a2012"
      />
      <path
        d="M70 200c18-50 40-80 46-40 4 28-16 36-8 62"
        fill="none"
        stroke="#5a3218"
        strokeWidth="10"
        strokeLinecap="round"
      />
      <path
        d="M300 40c-8 40-4 70 10 110"
        stroke="#2d4a28"
        strokeWidth="7"
        fill="none"
      />
      <ellipse cx="308" cy="78" rx="16" ry="8" fill="#3d5c36" />
      <ellipse cx="292" cy="108" rx="18" ry="8" fill="#4a6a40" />
      <ellipse cx="318" cy="126" rx="14" ry="7" fill="#355232" />
      <ellipse cx="86" cy="228" rx="22" ry="8" fill="#6a3a18" opacity=".7" />
      <ellipse cx="140" cy="236" rx="30" ry="9" fill="#4a2410" opacity=".8" />
    </>
  );
}

export default function TankArt({ variant = "community", className = "" }) {
  const scene = scenes[variant] || scenes.community;
  const gid = `g-${variant}`;

  return (
    <svg
      className={className}
      viewBox="0 0 400 260"
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label={`${variant} tank illustration`}
    >
      <defs>
        <linearGradient id={gid} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#e2b56a" />
          <stop offset="38%" stopColor="#b56a32" />
          <stop offset="72%" stopColor="#5a2a14" />
          <stop offset="100%" stopColor="#140806" />
        </linearGradient>
      </defs>
      <rect width="400" height="260" fill={`url(#${gid})`} />
      <ellipse cx="200" cy="-10" rx="180" ry="70" fill="#ffe4b0" opacity=".18" />
      <WoodAndPlants />
      {scene.body}
    </svg>
  );
}
