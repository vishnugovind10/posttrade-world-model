"use client";

import { useMemo, useState } from "react";
import evaluation from "../../../public/world-model-rollouts.json";

export default function RolloutExplorer() {
  const [scenario, setScenario] = useState("infrastructure_outage");
  const [policy, setPolicy] = useState("coordinated");
  const rows = useMemo(() => evaluation.rollouts.filter((row) => row.scenario === scenario && row.policy === policy), [scenario, policy]);
  return <article className="panel rollout">
    <p className="eyebrow">FIVE STEP MODEL ROLLOUT</p><h2>Counterfactual aggregate state</h2>
    <div className="control-row"><label>Scenario<select value={scenario} onChange={(event) => setScenario(event.target.value)}>{evaluation.scenarios.map((item) => <option key={item} value={item}>{item.replaceAll("_", " ")}</option>)}</select></label>
    <label>Policy<select value={policy} onChange={(event) => setPolicy(event.target.value)}>{evaluation.policies.map((item) => <option key={item} value={item}>{item}</option>)}</select></label></div>
    <div className="table-wrap"><table><thead><tr><th>Step</th><th>Settled predicted</th><th>Pending predicted</th><th>Mean ensemble SD</th></tr></thead><tbody>{rows.map((row) => <tr key={row.horizon}><td>+{row.horizon}</td><td>{row.settled_count.toFixed(2)}</td><td>{row.pending.toFixed(2)}</td><td>{row.ensemble_sd_mean.toFixed(4)}</td></tr>)}</tbody></table></div>
    <p className="muted">Recursive forecasts start from a held-out simulator state and apply the fixed scenario/policy condition. State values are projected to non-negative values. This illustrates model rollout error risk; the simulator remains authoritative.</p>
  </article>;
}
