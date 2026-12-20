import Link from "next/link";

export default function AboutPage() {
  return <main><nav><Link href="/">PTWM / RESEARCH WORKBENCH</Link><Link href="/research">Research →</Link></nav>
    <section className="hero"><p className="eyebrow">ABOUT THIS PROJECT</p><h1>From transaction controls to system dynamics.</h1><p className="intro">PostTrade World Model is an open-source synthetic research platform for making post-trade dependencies executable, inspectable and reproducible.</p></section>
    <section className="grid"><article className="panel"><p className="eyebrow">IMPLEMENTATION</p><h2>Mechanistic simulation + learned prediction</h2><p>The Python simulator is authoritative for generated outcomes. The nonlinear transition ensemble is trained on those synthetic traces and measured on separate seeds. Neither is connected to live financial infrastructure.</p></article><article className="panel"><p className="eyebrow">RESEARCH CARE</p><h2>Claims follow evidence</h2><p>Regulatory sources, model assumptions, simulator outputs and learned predictions are kept distinct. Prior settlement simulation work is credited. Synthetic performance is never described as actual market behaviour.</p></article></section>
    <section className="note"><p className="eyebrow">PROJECT LINKS</p><p><a href="https://github.com/vishnugovind10/posttrade-world-model">Source repository ↗</a> · <Link href="/methodology">Methodology</Link> · <Link href="/world-model">Model evaluation</Link></p></section>
    <footer><Link href="/">← Home</Link><span>Open synthetic research workbench</span></footer>
  </main>;
}
