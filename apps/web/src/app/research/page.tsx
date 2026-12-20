const references = [
  ["EU T+1 transition", "https://www.esma.europa.eu/press-news/esma-news/one-year-go-t1-settlement-regulatory-framework-complete-now-lets-make-it"],
  ["Regulation (EU) 2025/2075", "https://eur-lex.europa.eu/eli/reg/2025/2075/oj/eng"],
  ["ECB TARGET Services Annual Report 2025", "https://www.ecb.europa.eu/press/targetservar/html/ecb.targetservar2025.en.html"],
  ["BOF-PSS3 settlement simulator", "https://www.suomenpankki.fi/en/money-and-payments/payment-and-settlement-system-simulator/"],
  ["BIS AI Agents for Cash Management, WP 1310", "https://www.bis.org/publications/working-paper-1310-ai-agents-cash-management-payment-systems"],
  ["BIS Auction-Based Liquidity Saving Mechanisms, WP 1318", "https://www.bis.org/publications/working-paper-1318-auction-based-liquidity-saving-mechanisms"],
  ["World Models, Ha and Schmidhuber", "https://arxiv.org/abs/1803.10122"],
  ["Model-based Reinforcement Learning: A Survey", "https://arxiv.org/abs/2006.16712"],
];
export default function ResearchPage() {
  return <main><nav><Link href="/">PTWM / RESEARCH WORKBENCH</Link><Link href="/methodology">Methodology →</Link></nav>
    <section className="hero"><p className="eyebrow">RESEARCH / CONTEXT</p><h1>Operational dependencies matter.</h1><p className="intro">The EU T+1 transition shortens settlement timing for covered securities transactions. That creates a useful setting to examine how allocations, confirmations, funding, asset availability and infrastructure windows interact.</p></section>
    <section className="grid"><article className="panel"><p className="eyebrow">RESEARCH QUESTION</p><h2>Can action-conditioned transition models predict selected system states and support better interventions?</h2><p>Prediction quality and decision quality are evaluated separately. Initial hypotheses are propositions to test, not findings.</p></article><article className="panel"><p className="eyebrow">PRIOR ART</p><h2>Settlement simulation already exists</h2><p>BOF-PSS3 supports payment/securities settlement simulation and agent-based participant rules. This project narrows its scope to an inspectable synthetic T+1 workflow and reproducible action-conditioned transition experiments.</p></article></section>
    <article className="panel reference-list"><p className="eyebrow">PRIMARY SOURCES AND RESEARCH</p><h2>Read the source material</h2>{references.map(([label, url]) => <a className="policy" key={label} href={url} target="_blank" rel="noreferrer"><span>{label}</span><small>↗</small></a>)}</article>
    <footer><Link href="/">← Home</Link><span>Verified publications and source documents</span></footer>
  </main>;
}
import Link from "next/link";
