import checkInText from "../../docs/project_checkin1/response1.txt?raw";

export default function CheckIn() {
  return (
    <main className="page">
      <div className="wrap">
        <div className="kicker">course deliverable</div>
        <pre className="checkin-original">{checkInText}</pre>
      </div>
    </main>
  );
}
