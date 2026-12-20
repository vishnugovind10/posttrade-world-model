import evaluation from "../../../public/world-model.json";
import RolloutExplorer from "./RolloutExplorer";
import Link from "next/link";

export default function WorldModelPage() {
  const modelMae = evaluation.mae_model_normalized.reduce((sum, value) => sum + value, 0) / evaluation.mae_model_normalized.length;
  const linearMae = evaluation.mae_linear_normalized.reduce((sum, value) => sum + value, 0) / evaluation.mae_linear_normalized.length;
  const baselineMae = evaluation.mae_persistence_normalized.reduce((sum, value) => sum + value, 0) / evaluation.mae_persistence_normalized.length;
  const coverage = evaluation.interval_coverage_by_target.reduce((sum, value) => sum + value, 0) / evaluation.interval_coverage_by_target.length;
  return <main><nav><Link href="/">PTWM / RESEARCH WORKBENCH</Link><Link href="/explorer">Scenario lab →</Link></nav>
    <section className="hero"><p className="eyebrow">PREDICT / VALIDATE</p><h1>Learned state transitions</h1><p className="intro">An action-conditioned ridge ensemble predicts selected next-step aggregate state variables. The simulator remains the outcome authority.</p></section>
    <section className="metrics"><div><b>{evaluation.train_transitions.toLocaleString()}</b><span>training transitions</span></div><div><b>{evaluation.test_transitions.toLocaleString()}</b><span>held-out transitions</span></div><div><b>{evaluation.ensemble_size}</b><span>bootstrap members</span></div><div><b>{(coverage * 100).toFixed(1)}%</b><span>marginal interval coverage</span></div></section>
    <section className="grid"><article className="panel"><p className="eyebrow">NORMALISED TEST MAE</p><h2>Model comparisons</h2><div className="policy"><span>Nonlinear RFF ridge ensemble</span><b>{modelMae.toFixed(4)}</b></div><div className="policy"><span>Linear ridge</span><b>{linearMae.toFixed(4)}</b></div><div className="policy"><span>Training mean baseline</span><b>{baselineMae.toFixed(4)}</b></div><p className="muted">Mean across nine target variables; target-wise errors and predictions are in the downloadable evaluation output.</p></article>
    <article className="panel"><p className="eyebrow">UNCERTAINTY</p><h2>Held-out calibration</h2><p>Marginal intervals are calibrated on separate seeds using split conformal absolute residuals. Ensemble spread is reported as a model disagreement proxy.</p><p className="muted">Coverage is synthetic and marginal. It does not establish conditional coverage under new shock families or real-world calibration.</p><a className="data-link" href="/world-model.json" download>Download evaluation and predictions ↗</a></article></section>
    <RolloutExplorer />
    <section className="note"><p className="eyebrow">BOUNDARY</p><h2>Predictive accuracy and decision quality are separate questions.</h2><p className="muted">This model predicts one-step aggregate state transitions. It does not choose policies, control live systems, or prove that a policy improves outcomes.</p></section>
    <footer><Link href="/">← Home</Link><span>Action-conditioned synthetic transition model</span></footer>
  </main>;
}
