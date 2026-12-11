import { useState } from "react";
import { ClipboardCheck, Gauge, SlidersHorizontal } from "lucide-react";
import { CopyId, Empty, ErrorBox, Loading, Panel, useResource } from "../components/ui";
import { LoadChart, ProbabilityHistoryChart, ReadinessChart } from "../components/charts";
import {
  EndpointCard,
  Explanation,
  InterpretationPanel,
  PredictionCard,
  ReadingGuide,
} from "../components/analysis/Analysis";
import { SET_TEXT, setKind } from "../components/analysis/interpret";
import { PlayerAvatar } from "../components/player/PlayerAvatar";
import { identityFor } from "../adapters/players";
import { num, pct, short } from "../lib/format";
import type { Profile } from "../types";

const STEPS = [
  { id: "an-what", label: "What is estimated?" },
  { id: "an-output", label: "What did the model output?" },
  { id: "an-why", label: "Why?" },
  { id: "an-reliability", label: "How reliable is the evidence?" },
  { id: "an-details", label: "Full details & limits" },
];

export function AthleteView({
  id,
  date,
  onSandbox,
  onModelLab,
}: {
  id: string;
  date: string;
  onSandbox: () => void;
  onModelLab: () => void;
}) {
  const { data: p, error, loading, reload } = useResource<Profile>(
    `/athletes/${encodeURIComponent(id)}?as_of=${date}`,
  );
  const [tab, setTab] = useState("history");
  if (error) return <ErrorBox error={error} retry={reload} />;
  if (loading || !p) return <Loading />;
  const who = identityFor(id);
  const pr = p.prediction;
  return (
    <>
      <div className="athlete-header">
        <PlayerAvatar athleteId={id} size={56} />
        <div>
          <span className="eyebrow">Athlete {short(id)} · UI alias {who.alias}</span>
          <h2>{who.label}</h2>
          <CopyId id={id} />
        </div>
        <button className="button primary" onClick={onSandbox}>
          <SlidersHorizontal size={16} aria-hidden="true" />
          Open sandbox
        </button>
      </div>
      <div className="tabs" role="group" aria-label="Athlete views">
        <button aria-pressed={tab === "history"} className={tab === "history" ? "active" : ""} onClick={() => setTab("history")}>
          Athlete history
        </button>
        <button aria-pressed={tab === "analysis"} className={tab === "analysis" ? "active" : ""} onClick={() => setTab("analysis")}>
          AI analysis
        </button>
      </div>
      {tab === "analysis" ? (
        <>
          <ReadingGuide steps={STEPS} />
          <div className="two-col">
            <EndpointCard id="an-what" step={1} />
            <PredictionCard p={pr} id="an-output" step={2} plain />
          </div>
          <Explanation p={pr} id="an-why" step={3} />
          <div className="two-col">
            <Panel id="an-reliability" step={4} title="How reliable is this evidence?" sub="Data quality, uncertainty and cohort evidence">
              <ul className="evidence-list">
                <li>
                  <ClipboardCheck size={18} aria-hidden="true" />
                  <div>
                    <strong>Data behind this score</strong>
                    <p>
                      {pr.quality.baseline_observations} of 28 baseline days reported · 7-day reporting{" "}
                      {pct(pr.quality.wellness_adherence_7d)} · latest report {num(pr.quality.last_report_age_days, 0)} day(s)
                      old. The quality gate needs 14 reports in 28 days, ≥5 in 7 days and a report within 2 days.
                      Adherence is not statistical confidence.
                    </p>
                  </div>
                </li>
                <li>
                  <Gauge size={18} aria-hidden="true" />
                  <div>
                    <strong>Uncertainty for this cutoff — {SET_TEXT[setKind(pr.conformal_set)].title}</strong>
                    <p>{SET_TEXT[setKind(pr.conformal_set)].body}</p>
                  </div>
                </li>
              </ul>
              <p className="caption">
                No per-player confidence percentage or probability band is computed. Cohort-level discrimination,
                calibration and coverage — including targets that were not met — are reported in Model lab.
              </p>
              <button className="button ghost small" onClick={onModelLab}>
                Open measured cohort evidence
              </button>
            </Panel>
            <InterpretationPanel p={pr} secondaryReason={p.secondary_endpoint.reason} id="an-details" step={5} />
          </div>
        </>
      ) : (
        <>
          <div className="two-col">
            <Panel title="Personal readiness history" sub="Observed reports / 10 · dashed line: past-only 28-day baseline">
              <ReadinessChart data={p.history} baseline={p.baseline} />
            </Panel>
            <PredictionCard p={pr} />
          </div>
          <div className="two-col">
            <Panel title="Recorded training load" sub="RPE × duration (minutes) · missing days stay missing">
              <LoadChart data={p.history} />
            </Panel>
            <Panel title="Model probability history" sub="Past cutoffs only · null values are abstentions">
              <ProbabilityHistoryChart data={p.risk_history} />
            </Panel>
          </div>
          <Panel
            title="Recorded injury reports"
            sub="Self-reported locations and severity; reports are not independent injury events"
          >
            {p.injury_reports.length ? (
              <div className="report-list">
                {p.injury_reports
                  .slice(-12)
                  .reverse()
                  .map((r, i) => (
                    <div key={`${r.report_date}-${i}`}>
                      <span>{r.report_date}</span>
                      <code>{r.report}</code>
                    </div>
                  ))}
              </div>
            ) : (
              <Empty title="No earlier recorded reports">Absence of a report does not establish absence of injury.</Empty>
            )}
          </Panel>
        </>
      )}
    </>
  );
}
