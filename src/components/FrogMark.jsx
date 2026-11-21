export function FrogGlyph() {
  return (
    <>
      <ellipse cx="206" cy="176" rx="40" ry="22" fill="#4a2410" />
      <ellipse cx="176" cy="164" rx="16" ry="12" fill="#8b4a22" />
      <ellipse cx="236" cy="164" rx="16" ry="12" fill="#8b4a22" />
      <circle cx="172" cy="160" r="4" fill="#1a0906" />
      <circle cx="240" cy="160" r="4" fill="#1a0906" />
      <path d="M170 190c-18 16-8 28 10 18" fill="#2a1208" />
      <path d="M242 190c18 16 8 28-10 18" fill="#2a1208" />
    </>
  );
}

export default function FrogMark({ className = "" }) {
  return (
    <svg
      className={className}
      viewBox="148 148 116 76"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <FrogGlyph />
    </svg>
  );
}
