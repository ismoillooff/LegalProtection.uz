import { createFileRoute, Link } from "@tanstack/react-router";
import { motion } from "framer-motion";
import { ArrowRight, CheckCircle2, ShieldCheck, BadgeCheck, Building2 } from "lucide-react";
import { SiteLayout } from "@/components/site/SiteLayout";
import { Reveal, SectionTitle } from "@/components/site/Reveal";
import { PageHero } from "@/components/site/PageHero";
import { ServiceIcon } from "@/components/site/ServiceIcon";
import { useCms, useText } from "@/lib/cms";
import { workflow, guarantees, industries, faq } from "@/data/site";
import heroServices from "@/assets/hero-services.jpg";
import { textFromRouteMatches } from "@/lib/texts";

export const Route = createFileRoute("/services")({
  component: ServicesPage,
  head: ({ matches }) => ({
    meta: [
      { title: textFromRouteMatches(matches, "services.seo.title") },
      {
        name: "description",
        content: textFromRouteMatches(matches, "services.seo.description"),
      },
      { property: "og:title", content: textFromRouteMatches(matches, "services.seo.title") },
      { property: "og:image", content: heroServices },
    ],
  }),
});

function ServicesPage() {
  const { services, pricing, consultations: consultationTypes } = useCms();
  const text = useText();
  const comparisonRows = [
    [
      text("services.compare.0.feature"),
      text("services.compare.0.basic"),
      text("services.compare.0.standard"),
      text("services.compare.0.premium"),
    ],
    [text("services.compare.1.feature"), "—", "✓", "✓"],
    [
      text("services.compare.2.feature"),
      "—",
      text("services.compare.2.standard"),
      text("services.compare.2.premium"),
    ],
    [text("services.compare.3.feature"), "—", "—", "✓"],
    [text("services.compare.4.feature"), "—", "—", "✓"],
    [text("services.compare.5.feature"), "—", "✓", "✓"],
  ];
  return (
    <SiteLayout>
      <PageHero
        eyebrow={text("services.hero.eyebrow")}
        image={heroServices}
        title={
          <>
            {text("services.hero.title_1")}{" "}
            <span className="text-gradient-gold">{text("services.hero.title_2")}</span>{" "}
            {text("services.hero.title_3")}
          </>
        }
        description={text("services.hero.description")}
      />

      {/* SERVICES GRID */}
      <section className="container-px mx-auto max-w-7xl py-24 md:py-32">
        <SectionTitle
          eyebrow={text("services.list.eyebrow")}
          title={text("services.list.title")}
          description={text("services.list.description")}
        />
        <div className="mt-16 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {services.map((s, i) => (
            <Reveal key={s.slug} delay={i * 0.05}>
              <motion.div
                whileHover={{ y: -6 }}
                className="group relative h-full overflow-hidden rounded-2xl border border-border bg-card p-8 shadow-card transition-shadow hover:shadow-elegant"
              >
                <div className="absolute right-0 top-0 h-32 w-32 translate-x-12 -translate-y-12 rounded-full bg-[color:var(--gold)]/10 blur-2xl transition-transform duration-500 group-hover:translate-x-6 group-hover:-translate-y-6" />
                <div className="relative">
                  <div className="inline-flex h-14 w-14 items-center justify-center rounded-xl bg-[color:var(--navy)] text-[color:var(--gold)] transition-colors group-hover:bg-[color:var(--gold)] group-hover:text-[color:var(--navy)]">
                    <ServiceIcon name={s.icon} className="h-6 w-6" />
                  </div>
                  <h3 className="mt-6 font-display text-2xl">{s.name}</h3>
                  <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{s.short}</p>
                  <ul className="mt-5 space-y-2.5">
                    {s.details.map((d) => (
                      <li key={d} className="flex items-start gap-2 text-sm text-foreground/80">
                        <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[color:var(--gold)]" />
                        <span>{d}</span>
                      </li>
                    ))}
                  </ul>
                  <Link
                    to="/contact"
                    className="mt-7 inline-flex items-center gap-1.5 text-sm font-medium text-[color:var(--gold-deep)]"
                  >
                    {text("services.free_consultation")}
                    <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-1" />
                  </Link>
                </div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* WORKFLOW */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24 md:py-32">
          <SectionTitle
            eyebrow={text("services.workflow.eyebrow")}
            title={text("services.workflow.title")}
            description={text("services.workflow.description")}
            align="center"
          />
          <div className="mt-16 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {workflow.map((w, i) => (
              <Reveal key={w.step} delay={i * 0.08}>
                <motion.div
                  whileHover={{ y: -4 }}
                  className="relative h-full rounded-2xl border border-border bg-background p-7 shadow-card transition-shadow hover:shadow-elegant"
                >
                  <div className="absolute right-5 top-5 font-display text-5xl text-[color:var(--gold)]/15">
                    {text(`services.workflow.${i}.step`, w.step)}
                  </div>
                  <div className="relative">
                    <div className="inline-flex h-12 w-12 items-center justify-center rounded-xl bg-[color:var(--navy)] text-[color:var(--gold)]">
                      <w.icon className="h-5 w-5" />
                    </div>
                    <h3 className="mt-5 font-display text-xl">
                      {text(`services.workflow.${i}.title`, w.title)}
                    </h3>
                    <p className="mt-3 text-sm leading-relaxed text-muted-foreground">
                      {text(`services.workflow.${i}.description`, w.description)}
                    </p>
                  </div>
                </motion.div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* GUARANTEES */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <SectionTitle
          eyebrow={text("services.guarantees.eyebrow")}
          title={text("services.guarantees.title")}
          align="center"
        />
        <div className="mt-14 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {guarantees.map((g, i) => (
            <Reveal key={g.title} delay={i * 0.05}>
              <motion.div
                whileHover={{ y: -4 }}
                className="flex h-full items-start gap-4 rounded-2xl border border-border bg-card p-6 shadow-card"
              >
                <ShieldCheck className="mt-0.5 h-6 w-6 shrink-0 text-[color:var(--gold)]" />
                <div>
                  <div className="font-display text-lg">
                    {text(`services.guarantees.${i}.title`, g.title)}
                  </div>
                  <p className="mt-1.5 text-sm text-muted-foreground">
                    {text(`services.guarantees.${i}.text`, g.text)}
                  </p>
                </div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* INDUSTRIES */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24">
          <SectionTitle
            eyebrow={text("services.industries.eyebrow")}
            title={text("services.industries.title")}
            align="center"
          />
          <div className="mt-14 grid gap-4 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
            {industries.map((ind, i) => (
              <Reveal key={ind.name} delay={i * 0.04}>
                <motion.div
                  whileHover={{ y: -4 }}
                  className="rounded-2xl border border-border bg-background p-6 shadow-card"
                >
                  <Building2 className="h-6 w-6 text-[color:var(--gold)]" />
                  <div className="mt-4 font-display text-lg">
                    {text(`services.industries.${i}.name`, ind.name)}
                  </div>
                  <div className="mt-1 text-sm text-[color:var(--gold-deep)]">
                    {text(`services.industries.${i}.count`, ind.count)}
                  </div>
                </motion.div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* CONSULTATION TYPES */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <SectionTitle
          eyebrow={text("services.formats.eyebrow")}
          title={text("services.formats.title")}
          align="center"
        />
        <div className="mt-14 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
          {consultationTypes.map((c, i) => (
            <Reveal key={c.title} delay={i * 0.06}>
              <motion.div
                whileHover={{ y: -6 }}
                className="flex h-full flex-col rounded-3xl border border-border bg-card p-7 shadow-card transition-shadow hover:shadow-elegant"
              >
                <BadgeCheck className="h-7 w-7 text-[color:var(--gold)]" />
                <h3 className="mt-5 font-display text-xl">{c.title}</h3>
                <p className="mt-2 flex-1 text-sm text-muted-foreground">{c.desc}</p>
                <div className="mt-6 border-t border-border pt-4">
                  <span className="font-display text-lg text-[color:var(--gold-deep)]">
                    {c.price}
                  </span>
                </div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* PRICING */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24 md:py-32">
          <SectionTitle
            eyebrow={text("services.pricing.eyebrow")}
            title={text("services.pricing.title")}
            description={text("services.pricing.description")}
            align="center"
          />
          <div className="mt-16 grid gap-6 lg:grid-cols-3">
            {pricing.map((p, i) => (
              <Reveal key={p.name} delay={i * 0.08}>
                <motion.div
                  whileHover={{ y: -8 }}
                  className={`relative flex h-full flex-col overflow-hidden rounded-3xl p-8 transition-shadow ${p.highlight ? "bg-navy-gradient text-white shadow-elegant ring-2 ring-[color:var(--gold)]" : "border border-border bg-background shadow-card hover:shadow-elegant"}`}
                >
                  {p.highlight && (
                    <div className="absolute -right-20 -top-20 h-60 w-60 rounded-full bg-[color:var(--gold)]/15 blur-3xl" />
                  )}
                  <div className="relative">
                    <h3
                      className={`font-display text-2xl ${p.highlight ? "text-white" : "text-foreground"}`}
                    >
                      {p.name}
                    </h3>
                    <p
                      className={`mt-2 text-sm ${p.highlight ? "text-white/70" : "text-muted-foreground"}`}
                    >
                      {p.description}
                    </p>
                    <div className="mt-6 flex items-baseline gap-2">
                      <span
                        className={`font-display text-4xl ${p.highlight ? "text-gradient-gold" : "text-[color:var(--navy)]"}`}
                      >
                        {p.price}
                      </span>
                      <span
                        className={`text-sm ${p.highlight ? "text-white/60" : "text-muted-foreground"}`}
                      >
                        {p.suffix}
                      </span>
                    </div>
                    <ul
                      className={`mt-6 space-y-2.5 border-t pt-6 ${p.highlight ? "border-white/15" : "border-border"}`}
                    >
                      {p.features.map((f) => (
                        <li key={f} className="flex items-start gap-2.5 text-sm">
                          <CheckCircle2
                            className={`mt-0.5 h-4 w-4 shrink-0 ${p.highlight ? "text-[color:var(--gold)]" : "text-[color:var(--gold-deep)]"}`}
                          />
                          <span className={p.highlight ? "text-white/90" : "text-foreground"}>
                            {f}
                          </span>
                        </li>
                      ))}
                    </ul>
                    <Link
                      to="/contact"
                      className={`mt-7 inline-flex w-full items-center justify-center rounded-full px-6 py-3 text-sm font-medium transition-all ${p.highlight ? "bg-[color:var(--gold)] text-[color:var(--navy)] hover:bg-[color:var(--gold-deep)]" : "bg-[color:var(--navy)] text-white hover:bg-[color:var(--navy-deep)]"}`}
                    >
                      {text("services.pricing.select")}
                    </Link>
                  </div>
                </motion.div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* COMPARISON TABLE */}
      <section className="container-px mx-auto max-w-6xl py-24">
        <SectionTitle
          eyebrow={text("services.compare.eyebrow")}
          title={text("services.compare.title")}
          align="center"
        />
        <Reveal delay={0.1}>
          <div className="mt-12 overflow-hidden rounded-2xl border border-border bg-card shadow-card">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-[color:var(--navy)] text-white">
                  <tr>
                    <th className="px-6 py-4 text-left font-display">
                      {text("services.compare.header.feature")}
                    </th>
                    <th className="px-6 py-4 text-center font-display">
                      {text("services.compare.header.consultation")}
                    </th>
                    <th className="px-6 py-4 text-center font-display">
                      {text("services.compare.header.standard")}
                    </th>
                    <th className="px-6 py-4 text-center font-display">
                      {text("services.compare.header.premium")}
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {comparisonRows.map((row) => (
                    <tr key={row[0]} className="transition-colors hover:bg-[color:var(--cream)]">
                      <td className="px-6 py-4 font-medium">{row[0]}</td>
                      <td className="px-6 py-4 text-center text-muted-foreground">{row[1]}</td>
                      <td className="px-6 py-4 text-center text-[color:var(--gold-deep)]">
                        {row[2]}
                      </td>
                      <td className="px-6 py-4 text-center text-[color:var(--gold-deep)]">
                        {row[3]}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </Reveal>
      </section>

      {/* MINI FAQ */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-4xl py-24">
          <SectionTitle
            eyebrow={text("services.faq.eyebrow")}
            title={text("services.faq.title")}
            align="center"
          />
          <div className="mt-12 space-y-4">
            {faq.slice(0, 5).map((f, i) => (
              <Reveal key={f.q} delay={i * 0.04}>
                <details className="group rounded-2xl border border-border bg-background p-6 shadow-card open:shadow-elegant">
                  <summary className="cursor-pointer list-none font-display text-base md:text-lg">
                    <span className="text-[color:var(--gold-deep)]">▸</span>{" "}
                    {text(`shared.faq.${i}.q`, f.q)}
                  </summary>
                  <p className="mt-4 text-sm leading-relaxed text-muted-foreground">
                    {text(`shared.faq.${i}.a`, f.a)}
                  </p>
                </details>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <Reveal>
          <div className="rounded-3xl bg-[color:var(--navy)] p-10 text-white shadow-elegant md:p-16">
            <h3 className="font-display text-3xl md:text-4xl">{text("services.cta.title")}</h3>
            <p className="mt-4 max-w-2xl text-white/70">{text("services.cta.description")}</p>
            <Link
              to="/booking"
              className="mt-8 inline-flex items-center gap-2 rounded-full bg-[color:var(--gold)] px-7 py-3.5 text-sm font-medium text-[color:var(--navy)] hover:bg-[color:var(--gold-deep)] hover:shadow-gold"
            >
              {text("services.free_consultation")}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </Reveal>
      </section>
    </SiteLayout>
  );
}
