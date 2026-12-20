import benchmark from "../../public/benchmark.json";

const policies = ["FIFO", "Deadline priority", "Liquidity priority", "Coordinated"];
const stages = ["Allocation", "Confirmation", "Instruction", "Matching", "Funding", "Settlement"];
export default function Home() {
  const rows = policies.map((policy) => {
    const key = policy.toLowerCase().replace(" priority", "");
    const runs = benchmark.results.filter((run) => run.policy === key);
    return { policy, rate: runs.reduce((sum, run) => sum + run.settlement_rate, 0) / runs.length };
  });
  return <main>
    <nav><strong>PTWM <span>RESEARCH WORKBENCH</span></strong><div className="navlinks"><a href="/explorer">Explorer</a><a href="/world-model">World model</a><a href="/research">Research</a><a href="/methodology">Method</a><a href="/about">About</a><a href="https://github.com/vishnugovind10/posttrade-world-model">GitHub ↗</a></div></nav>
    <section className="hero"><p className="eyebrow">QUANTITATIVE AI / FINANCIAL MARKET INFRASTRUCTURE</p><h1>What happens to settlement<br/>when the system is under stress?</h1><p className="intro">An inspectable synthetic environment for exploring operational dependencies, liquidity constraints, and policy choices across a T+1 settlement network.</p><a className="button" href="#lab">Explore the workbench ↓</a></section>
    <section className="metrics"><div><b>6</b><span>participant roles</span></div><div><b>8</b><span>stress scenarios</span></div><div><b>4</b><span>decision policies</span></div><div><b>seeded</b><span>reproducible runs</span></div></section>
    <section className="grid" id="lab"><article className="panel wide"><p className="eyebrow">01 / SETTLEMENT WORKFLOW</p><h2>Dependencies shape outcomes</h2><div className="flow">{stages.map((s,i)=><div key={s}><i>0{i+1}</i>{s}</div>)}</div><p className="muted">Every obligation needs correct instructions, operational readiness, cash, securities, and available infrastructure before settlement can complete.</p></article>
    <article className="panel"><p className="eyebrow">02 / POLICY SPACE</p><h2>Settlement rate by policy</h2>{rows.map((row)=><div className="policy" key={row.policy}><span>{row.policy}</span><small>{(row.rate*100).toFixed(1)}%</small></div>)}<p className="muted">Mean across eight scenario families and 16 deterministic seed replications per family.</p><a className="data-link" href="/benchmark.json" download>Download benchmark JSON ↗</a></article>
    <article className="panel"><p className="eyebrow">03 / MODEL BOUNDARY</p><h2>Explicit first, learned next</h2><p>Version 0.1 starts with deterministic event rules and reproducible traces. These form the reference environment for future held-out evaluation of learned state-transition models.</p><div className="badge">CURRENT: RULE-BASED SIMULATOR</div></article></section>
    <section className="note"><p className="eyebrow">RESEARCH QUESTION</p><h2>Can action-conditioned transition models help identify interventions that improve both institutional and system outcomes?</h2><p className="muted">This workbench tests the question. It does not assume a positive result.</p></section>
    <footer><span>POSTTRADE WORLD MODEL · RESEARCH RELEASE</span><span>Synthetic research environment · No live market data</span></footer>
  </main>
}
