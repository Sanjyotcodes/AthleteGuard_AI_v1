import { useState } from "react";
import { Info } from "lucide-react";
import { Panel, Stat } from "../components/ui";
import { human, pct } from "../lib/format";
import type { Dataset } from "../types";

export function DatasetView({ data }: { data: Dataset }) {
  const [tab, setTab] = useState("overview");
  const tabs: [string, string][] = [
    ["overview", "Provenance & quality"],
    ["dictionary", "Data dictionary"],
    ["protocol", "Endpoint & validation protocol"],
  ];
  return (
    <>
      <div className="stats four">
        {[
          ["Athletes", data.counts.athletes],
          ["Wellness rows", data.counts.wellness_reports],
          ["Training sessions", data.counts.training_sessions],
          ["Injury reports", data.counts.injury_reports],
        ].map(([l, v]) => (
          <Stat key={l} label={String(l)} value={Number(v).toLocaleString()} note="Actual imported archive count" />
        ))}
      </div>
      <div className="tabs" role="group" aria-label="Dataset views">
        {tabs.map(([k, l]) => (
          <button key={k} aria-pressed={tab === k} className={tab === k ? "active" : ""} onClick={() => setTab(k)}>
            {l}
          </button>
        ))}
      </div>
      {tab === "overview" ? (
        <>
          <div className="two-col">
            <Panel title="SoccerMon" sub="Official subjective dataset · anonymized source IDs">
              <p>{data.attribution}</p>
              <dl className="facts">
                <div>
                  <dt>Source record</dt>
                  <dd>
                    <a href={data.url} target="_blank" rel="noreferrer">
                      Zenodo · 10033832
                    </a>
                  </dd>
                </div>
                <div>
                  <dt>License</dt>
                  <dd>
                    <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">
                      {data.license}
                    </a>
                  </dd>
                </div>
                <div>
                  <dt>Observed date range</dt>
                  <dd>
                    {data.min_date} — {data.max_date}
                  </dd>
                </div>
                <div>
                  <dt>Archive SHA-256</dt>
                  <dd className="mono wrap">{data.sha256}</dd>
                </div>
              </dl>
              <p className="caption">
                Counts reflect the downloaded archive and differ from some publication aggregates. Raw field observations and duplicates are
                preserved in the project audit.
              </p>
            </Panel>
            <Panel title="Reporting completeness" sub="Missing fraction among observed wellness rows">
              <div className="missing-list">
                {Object.entries(data.audit.missing_fraction).map(([k, v]) => (
                  <div key={k}>
                    <span>{human(k)}</span>
                    <div className="bar-track" aria-hidden="true">
                      <i style={{ width: `${(1 - v) * 100}%` }} />
                    </div>
                    <b className="tabular">{pct(1 - v, 2)}</b>
                  </div>
                ))}
              </div>
              <p className="caption">This is field completeness within submitted rows, not daily reporting adherence.</p>
            </Panel>
          </div>
          <Panel title="Team and season membership">
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Team</th>
                    <th>Season</th>
                    <th>Athletes</th>
                    <th>Calendar days</th>
                    <th>Readiness observations</th>
                  </tr>
                </thead>
                <tbody>
                  {data.audit.cohorts.map((r, i) => (
                    <tr key={i}>
                      <td>{r.team_id}</td>
                      <td>{r.season}</td>
                      <td className="tabular">{r.athletes}</td>
                      <td className="tabular">{Number(r.rows).toLocaleString()}</td>
                      <td className="tabular">{Number(r.readiness_observations).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="caption">{data.audit.membership}</p>
          </Panel>
          <div className="notice">
            <Info size={21} aria-hidden="true" />
            <div>
              <strong>Local data handling</strong>
              <p>{data.audit.duplicates}</p>
              <p>
                Import is a local command: <code>python -m ml.data_loader --download</code>. No browser upload accepts executable model files.
              </p>
            </div>
          </div>
        </>
      ) : (
        <Panel title={tab === "dictionary" ? "Verified fields and source semantics" : "Frozen prospective endpoint and split protocol"}>
          <pre className="document">{tab === "dictionary" ? data.dictionary : data.protocol}</pre>
        </Panel>
      )}
    </>
  );
}
