import checkInMd from "../../docs/project_checkin1/response1.md?raw";
import { renderMarkdown } from "../components/Markdown.jsx";

// The check-in is rendered from docs/project_checkin1/response1.md, so the site
// and the markdown draft stay the same document. Edit the markdown to update both.
const [head, ...sections] = checkInMd.split(/^## /m);

export default function CheckIn() {
  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">course deliverable</div>
        <div className="checkin-head">{renderMarkdown(head)}</div>

        <div className="checkin-grid">
          {sections.map((section) => {
            const newline = section.indexOf("\n");
            const title = section.slice(0, newline).trim();
            const body = section.slice(newline + 1);
            return (
              <article className="card checkin-card" key={title}>
                <h2 className="checkin-title">{title}</h2>
                {renderMarkdown(body)}
              </article>
            );
          })}
        </div>

        <p className="tiny muted">
          Source: docs/project_checkin1/response1.md. Highlighted brackets are
          still blank.
        </p>
      </div>
    </main>
  );
}
