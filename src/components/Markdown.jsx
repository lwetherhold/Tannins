import { Fragment } from "react";

// Minimal markdown renderer for the check-in draft. Supports headings (#, ##, ###),
// paragraphs, nested "-" and numbered lists, "- [x]" checkboxes, **bold**, `code`,
// and [bracketed] placeholders, which are highlighted so blanks stand out.

function inline(text, keyPrefix) {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\])/g);
  return parts.map((part, i) => {
    if (!part) return null;
    const key = `${keyPrefix}-${i}`;
    if (/^\*\*[^*]+\*\*$/.test(part)) return <strong key={key}>{part.slice(2, -2)}</strong>;
    if (/^`[^`]+`$/.test(part)) return <code key={key}>{part.slice(1, -1)}</code>;
    if (/^\[[^\]]+\]$/.test(part)) return <span key={key} className="fill">{part}</span>;
    return <Fragment key={key}>{part}</Fragment>;
  });
}

export function renderMarkdown(md) {
  const out = [];
  let para = [];
  let id = 0;
  const next = () => `md-${id++}`;

  const flush = () => {
    if (para.length) {
      const key = next();
      out.push(<p key={key}>{inline(para.join(" "), key)}</p>);
      para = [];
    }
  };

  for (const raw of md.split("\n")) {
    const line = raw.replace(/\s+$/, "");

    if (!line.trim()) {
      flush();
      continue;
    }

    const heading = line.match(/^(#{1,3})\s+(.*)$/);
    if (heading) {
      flush();
      const level = heading[1].length;
      const key = next();
      const Tag = level === 1 ? "h1" : level === 2 ? "h2" : "h3";
      out.push(<Tag key={key}>{inline(heading[2], key)}</Tag>);
      continue;
    }

    const item = line.match(/^(\s*)([-*]|\d+\.)\s+(.*)$/);
    if (item) {
      flush();
      const key = next();
      const depth = Math.floor(item[1].length / 2);
      const ordered = /\d+\./.test(item[2]);
      let marker = ordered ? item[2] : "•";
      let text = item[3];
      const box = text.match(/^\[( |x)\]\s+(.*)$/);
      if (box) {
        marker = box[1] === "x" ? "☑" : "☐";
        text = box[2];
      }
      out.push(
        <div key={key} className="md-item" style={{ paddingLeft: `${depth * 1.2}rem` }}>
          <span className="md-marker">{marker}</span>
          <span>{inline(text, key)}</span>
        </div>
      );
      continue;
    }

    para.push(line.trim());
  }

  flush();
  return out;
}
