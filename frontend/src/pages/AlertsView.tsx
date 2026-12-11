import { useState } from "react";
import { Check, ClipboardCheck } from "lucide-react";
import { Badge, Empty, ErrorBox, Loading, useResource } from "../components/ui";
import { PlayerAvatar, PlayerName } from "../components/player/PlayerAvatar";
import { api, query } from "../services/api";
import { human, pct } from "../lib/format";
import type { Alert } from "../types";

function AlertRow({ row, onSelect, onSaved }: { row: Alert; onSelect: (id: string) => void; onSaved: () => void }) {
  const [note, setNote] = useState(row.review?.note || "");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  return (
    <article className={`review-card ${row.status.toLowerCase()}`}>
      <div className="review-header">
        <button className="athlete-link" onClick={() => onSelect(row.athlete_id)}>
          <PlayerAvatar athleteId={row.athlete_id} size={30} />
          <PlayerName athleteId={row.athlete_id} />
        </button>
        <Badge status={row.status} />
        <strong className="tabular">{pct(row.probability, 1)}</strong>
        {row.review?.acknowledged && (
          <span className="reviewed">
            <Check size={15} aria-hidden="true" />
            Acknowledged
          </span>
        )}
      </div>
      <p className="muted">
        {row.reasons.length ? row.reasons.map(human).join(" · ") : "Elevated probability under the locked policy"} ·
        Reporting {pct(row.quality.wellness_adherence_7d)}
      </p>
      <label>
        Staff review note
        <textarea
          value={note}
          onChange={(e) => setNote(e.target.value)}
          maxLength={2000}
          placeholder="Record an observation for this review episode…"
        />
      </label>
      <div className="button-row">
        <button
          className="button ghost small"
          disabled={busy}
          onClick={async () => {
            setBusy(true);
            setError("");
            try {
              await api(`/alerts/${row.alert_id}`, {
                method: "PATCH",
                body: JSON.stringify({ acknowledged: true, note }),
              });
              onSaved();
            } catch (e) {
              setError((e as Error).message);
            } finally {
              setBusy(false);
            }
          }}
        >
          <ClipboardCheck size={16} aria-hidden="true" />
          {busy ? "Saving…" : row.review ? "Save review" : "Acknowledge & save"}
        </button>
        <small className="muted">
          {row.review
            ? `Last saved ${new Date(row.review.updated_at).toLocaleString()}`
            : "Review never changes the model state."}
        </small>
      </div>
      {error && (
        <p role="alert" className="error-text">
          {error}
        </p>
      )}
    </article>
  );
}

export function AlertsView({ team, date, onSelect }: { team: string; date: string; onSelect: (id: string) => void }) {
  const [filter, setFilter] = useState("");
  const { data, error, loading, reload } = useResource<{ rows: Alert[] }>(
    `/alerts${query(team, date)}${filter ? "&status=" + filter : ""}`,
  );
  return (
    <>
      <div className="section-toolbar">
        <p>Review episodes from the frozen policy. Watch and strict Alert are distinct.</p>
        <select value={filter} aria-label="Filter alert queue" onChange={(e) => setFilter(e.target.value)}>
          <option value="">Alert & Watch</option>
          <option value="ALERT">Alert only</option>
          <option value="WATCH">Watch only</option>
        </select>
      </div>
      {error ? (
        <ErrorBox error={error} retry={reload} />
      ) : loading ? (
        <Loading />
      ) : data?.rows.length ? (
        <div className="review-grid">
          {data.rows.map((r) => (
            <AlertRow key={r.alert_id} row={r} onSelect={onSelect} onSaved={reload} />
          ))}
        </div>
      ) : (
        <Empty title="No matching review episodes">
          No strict Alert is not medical clearance. Check data quality and the squad’s Watch states.
        </Empty>
      )}
    </>
  );
}
