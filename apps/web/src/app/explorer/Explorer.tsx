"use client";

import { useMemo, useState } from "react";
import benchmark from "../../../public/benchmark.json";

export default function Explorer() {
  const [scenario, setScenario] = useState("baseline");
  const summaries = useMemo(() => benchmark.summaries.filter((row) => row.scenario === scenario), [scenario]);
  return <section className="panel explorer">
    <label htmlFor="scenario">Stress scenario</label>
    <select id="scenario" value={scenario} onChange={(event) => setScenario(event.target.value)}>
      {benchmark.scenarios.map((item) => <option key={item} value={item}>{item.replaceAll("_", " ")}</option>)}
    </select>
    <div className="chart" aria-label={`Mean settlement rate under ${scenario}`}>
      {summaries.map((row) => <div className="barrow" key={row.policy}>
        <span>{row.policy}</span><div className="track"><i style={{ width: `${Math.max(2, row.mean_settlement_rate * 100)}%` }} /></div>
        <b>{(row.mean_settlement_rate * 100).toFixed(1)}%</b>
      </div>)}
    </div>
    <div className="table-wrap"><table><thead><tr><th>Policy</th><th>Mean delay ticks</th><th>Peak liquidity need</th><th>Funding cost proxy</th><th>Unsettled value</th><th>Runs</th></tr></thead>
      <tbody>{summaries.map((row) => <tr key={row.policy}><td>{row.policy}</td><td>{row.mean_delay_units.toFixed(2)}</td><td>€{row.mean_peak_liquidity_requirement.toFixed(0)}</td><td>€{row.mean_funding_cost_proxy.toFixed(2)}</td><td>€{row.mean_unsettled_value.toFixed(0)}</td><td>{row.replications}</td></tr>)}</tbody>
    </table></div>
    <p className="muted">Each value is calculated from the simulator output. Synthetic scenario and policy inputs; no observed market data.</p>
    <a className="data-link" href="/benchmark.json" download>Download all benchmark results ↗</a>
    <a className="data-link" href="/benchmark.csv" download>Download CSV ↗</a>
  </section>;
}
