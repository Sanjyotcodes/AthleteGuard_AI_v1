import React, { useMemo, useState } from "react";
import { Activity, Bell, ClipboardCheck, Download, Eye, Search, Shield } from "lucide-react";
import { Badge, Empty, Panel, Stat } from "../components/ui";
import { ReadinessChart } from "../components/charts";
import { PlayerAvatar, PlayerName } from "../components/player/PlayerAvatar";
import { identityFor, matchesQuery } from "../adapters/players";
import { human, num, pct, short, statusNames } from "../lib/format";
import type { Prediction, Squad } from "../types";

export function Roster({ rows, onSelect }: { rows: Prediction[]; onSelect: (id: string) => void }) {
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");
  const [sort, setSort] = useState("priority");
  const list = useMemo(() => {
    const filtered = rows.filter(
      (r) => matchesQuery(r.athlete_id, search) && (filter === "all" || r.status === filter),
    );
    if (sort === "readiness") filtered.sort((a, b) => (a.readiness_latest ?? -1) - (b.readiness_latest ?? -1));
    if (sort === "id") filtered.sort((a, b) => a.athlete_id.localeCompare(b.athlete_id));
    return filtered;
  }, [rows, search, filter, sort]);
  const download = () => {
    // Identical CSV columns to the baseline export (source IDs, no aliases or draft data).
    const text = [
      "athlete_id,as_of,mode,status,probability,reporting_adherence",
      ...list.map((r) =>
        [r.athlete_id, r.as_of, r.mode, r.status, r.probability ?? "", r.quality.wellness_adherence_7d ?? ""].join(","),
      ),
    ].join("\n");
    const url = URL.createObjectURL(new Blob([text], { type: "text/csv" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = "athleteguard-replay.csv";
    a.click();
    URL.revokeObjectURL(url);
  };
  return (
    <Panel
      title="Squad roster"
      sub={`${list.length} of ${rows.length} athletes · anonymized source IDs · UI aliases are not names`}
      action={
        <button className="button ghost small" onClick={download}>
          <Download size={15} aria-hidden="true" />
          Export CSV
        </button>
      }
    >
      <div className="table-controls">
        <label className="search">
          <Search size={16} aria-hidden="true" />
          <input
            aria-label="Search athlete ID or alias"
            placeholder="Search athlete ID or alias"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
        <select aria-label="Filter roster status" value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="all">All statuses</option>
          {Object.entries(statusNames).map(([v, l]) => (
            <option key={v} value={v}>
              {l}
            </option>
          ))}
        </select>
        <select aria-label="Sort roster" value={sort} onChange={(e) => setSort(e.target.value)}>
          <option value="priority">Review priority</option>
          <option value="readiness">Readiness: low first</option>
          <option value="id">Athlete ID</option>
        </select>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Athlete</th>
              <th>Monitoring status</th>
              <th>3-day decline</th>
              <th>Latest readiness</th>
              <th>7-day reporting</th>
              <th>Review</th>
            </tr>
          </thead>
          <tbody>
            {list.map((r) => (
              <tr key={r.athlete_id}>
                <td>
                  <button className="athlete-link" onClick={() => onSelect(r.athlete_id)}>
                    <PlayerAvatar athleteId={r.athlete_id} size={30} />
                    <PlayerName athleteId={r.athlete_id} />
                  </button>
                </td>
                <td>
                  <Badge status={r.status} />
                </td>
                <td>
                  <strong className="tabular">{pct(r.probability, 1)}</strong>
                  {r.probability == null && (
                    <small className="reason">{human(r.reasons[0] || "unavailable")}</small>
                  )}
                </td>
                <td>
                  <span className="tabular">{num(r.readiness_latest, 1)}</span> <span className="muted">/ 10</span>
                </td>
                <td>
                  <div className="adherence">
                    <span className="tabular">{pct(r.quality.wellness_adherence_7d)}</span>
                    <div aria-hidden="true">
                      <i style={{ width: pct(r.quality.wellness_adherence_7d) }} />
                    </div>
                  </div>
                </td>
                <td>
                  <button
                    className="icon-button"
                    aria-label={`Review ${identityFor(r.athlete_id).label} (${short(r.athlete_id)})`}
                    onClick={() => onSelect(r.athlete_id)}
                  >
                    <Eye size={18} aria-hidden="true" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {list.length === 0 && (
        <Empty title="No athletes match">Change your filter or choose a date with recorded team activity.</Empty>
      )}
    </Panel>
  );
}

export function SquadView({
  squad,
  onSelect,
  tacticsPreview,
}: {
  squad: Squad;
  onSelect: (id: string) => void;
  tacticsPreview?: React.ReactNode;
}) {
  const n = squad.rows.length;
  const scored = squad.rows.filter((r) => r.probability != null);
  const average = scored.length ? scored.reduce((a, b) => a + (b.probability || 0), 0) / scored.length : null;
  const distribution = [
    { label: "0–20%", n: 0 },
    { label: "20–40%", n: 0 },
    { label: "40–60%", n: 0 },
    { label: "60–80%", n: 0 },
    { label: "80–100%", n: 0 },
  ];
  scored.forEach((r) => distribution[Math.min(4, Math.floor((r.probability || 0) * 5))].n++);
  const peak = Math.max(1, ...distribution.map((v) => v.n));
  return (
    <>
      <div className="stats four">
        <Stat label="Alert" value={squad.counts.ALERT} note="Strict calibrated + conformal rule" kind="alert-stat" icon={<Bell size={19} aria-hidden="true" />} />
        <Stat label="Watch" value={squad.counts.WATCH} note="Review probability and uncertainty" kind="watch-stat" icon={<Eye size={19} aria-hidden="true" />} />
        <Stat label="Routine monitoring" value={squad.counts.ROUTINE} note="Continued monitoring; not clearance" kind="routine-stat" icon={<Activity size={19} aria-hidden="true" />} />
        <Stat
          label="Insufficient data"
          value={squad.counts.INSUFFICIENT_DATA + squad.counts.MODEL_UNAVAILABLE}
          note="No score until requirements are met"
          kind="insufficient-stat"
          icon={<ClipboardCheck size={19} aria-hidden="true" />}
        />
      </div>
      <div className="overview-grid">
        <Panel
          title="Readiness over time"
          sub="Team mean of observed reports · prior 28 days · scale 1–10"
          action={
            <span className="legend">
              <i aria-hidden="true" />
              Observed readiness
            </span>
          }
        >
          {squad.trend.length ? <ReadinessChart data={squad.trend} /> : <Empty title="No recent reports" />}
        </Panel>
        <Panel title="Scoring coverage" sub="At the selected morning cutoff">
          <div className="coverage-top">
            <div
              className="coverage-ring"
              style={{ "--coverage": `${n ? (scored.length / n) * 100 : 0}%` } as React.CSSProperties}
            >
              <div>
                <strong>
                  {scored.length}
                  <span>/{n}</span>
                </strong>
                <small>scored athletes</small>
              </div>
            </div>
            <div>
              <span className="eyebrow">Mean probability</span>
              <strong className="coverage-prob">{pct(average, 1)}</strong>
              <small className="muted">Among scored athletes</small>
            </div>
          </div>
          <div className="distribution" role="list" aria-label="Probability distribution among scored athletes">
            {distribution.map((b) => (
              <div key={b.label} role="listitem" aria-label={`${b.label}: ${b.n} athletes`}>
                <div className="distribution-track" aria-hidden="true">
                  <i style={{ height: `${Math.max(0, (b.n / peak) * 65)}px` }} />
                </div>
                <b>{b.n}</b>
                <small>{b.label}</small>
              </div>
            ))}
          </div>
          <p className="caption">Probability of future observed readiness decline, not injury probability.</p>
        </Panel>
      </div>
      {tacticsPreview}
      <Roster rows={squad.rows} onSelect={onSelect} />
      <div className="context-strip">
        <Shield size={18} aria-hidden="true" />
        <span>
          Quality first: 14 reports in 28 days, at least 5 in 7 days, latest report within 2 days, and a variable
          baseline.
        </span>
      </div>
    </>
  );
}
