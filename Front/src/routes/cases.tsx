import { createFileRoute, Link } from "@tanstack/react-router";
import { motion } from "framer-motion";
import { useMemo, useState } from "react";
import { Calendar, Tag, Clock, ArrowRight, Quote, TrendingUp } from "lucide-react";
import { SiteLayout } from "@/components/site/SiteLayout";
import { Reveal, SectionTitle } from "@/components/site/Reveal";
import { PageHero } from "@/components/site/PageHero";
import { caseStats, testimonials, industries } from "@/data/site";
import { useCms, useText } from "@/lib/cms";
import heroCases from "@/assets/hero-cases.jpg";
import { textFromRouteMatches } from "@/lib/texts";

export const Route = createFileRoute("/cases")({
  component: CasesPage,
  head: ({ matches }) => ({
    meta: [
      { title: textFromRouteMatches(matches, "cases.seo.title") },
      { name: "description", content: textFromRouteMatches(matches, "cases.seo.description") },
      { property: "og:title", content: textFromRouteMatches(matches, "cases.seo.title") },
      { property: "og:image", content: heroCases },
    ],
  }),
});

function CasesPage() {
  const { cases } = useCms();
  const text = useText();
  const categories = useMemo(() => Array.from(new Set(cases.map((c) => c.category))), [cases]);
  const [filter, setFilter] = useState<string>("");
  const filtered = useMemo(
    () => (!filter ? cases : cases.filter((c) => c.category === filter)),
    [cases, filter],
  );

  return (
    <SiteLayout>
      <PageHero
        eyebrow={text("cases.hero.eyebrow")}
        image={heroCases}
        title={
          <>
            {text("cases.hero.title_1")}{" "}
            <span className="text-gradient-gold">{text("cases.hero.title_2")}</span>,{" "}
            {text("cases.hero.title_3")}
          </>
        }
        description={text("cases.hero.description")}
      />

      {/* CASE STATS */}
      <section className="bg-navy-gradient text-white">
        <div className="container-px mx-auto max-w-7xl py-16">
          <div className="grid grid-cols-2 gap-8 md:grid-cols-4">
            {caseStats.map((s, i) => (
              <Reveal key={s.label} delay={i * 0.06}>
                <div className="text-center md:text-left">
                  <div className="font-display text-5xl text-[color:var(--gold)] md:text-6xl">
                    {text(`cases.stats.${i}.value`, s.value)}
                  </div>
                  <div className="mt-2 text-xs uppercase tracking-[0.2em] text-white/60">
                    {text(`cases.stats.${i}.label`, s.label)}
                  </div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* FILTER */}
      <section className="container-px mx-auto max-w-7xl pt-16">
        <Reveal>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => setFilter("")}
              className={`rounded-full px-5 py-2 text-sm font-medium transition-all ${!filter ? "bg-[color:var(--navy)] text-white shadow-elegant" : "border border-border bg-card text-muted-foreground hover:border-[color:var(--gold)] hover:text-foreground"}`}
            >
              {text("cases.all")}
            </button>
            {categories.map((c) => (
              <button
                key={c}
                onClick={() => setFilter(c)}
                className={`rounded-full px-5 py-2 text-sm font-medium transition-all ${filter === c ? "bg-[color:var(--navy)] text-white shadow-elegant" : "border border-border bg-card text-muted-foreground hover:border-[color:var(--gold)] hover:text-foreground"}`}
              >
                {c}
              </button>
            ))}
          </div>
        </Reveal>
      </section>

      {/* CASES */}
      <section className="container-px mx-auto max-w-7xl py-12 md:py-16">
        <div className="space-y-8">
          {filtered.map((c, i) => (
            <Reveal key={c.id} delay={i * 0.05}>
              <motion.article
                whileHover={{ y: -3 }}
                className="group rounded-2xl border border-border bg-card p-8 shadow-card transition-shadow hover:shadow-elegant md:p-10"
              >
                <div className="flex flex-wrap items-center gap-3 text-xs">
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-[color:var(--gold)]/15 px-3 py-1 font-medium uppercase tracking-wider text-[color:var(--gold-deep)]">
                    <Tag className="h-3 w-3" /> {c.category}
                  </span>
                  <span className="inline-flex items-center gap-1.5 text-muted-foreground">
                    <Calendar className="h-3 w-3" /> {c.date}
                  </span>
                  <span className="inline-flex items-center gap-1.5 text-muted-foreground">
                    <Clock className="h-3 w-3" /> {c.duration}
                  </span>
                </div>
                <h3 className="mt-5 font-display text-3xl leading-snug">{c.title}</h3>
                <div className="mt-8 grid gap-6 md:grid-cols-3">
                  {[
                    { label: text("cases.card.problem"), value: c.problem },
                    { label: text("cases.card.solution"), value: c.solution },
                    { label: text("cases.card.result"), value: c.result, accent: true },
                  ].map((b) => (
                    <div
                      key={b.label}
                      className={`rounded-xl p-5 ${b.accent ? "bg-[color:var(--navy)] text-white" : "bg-[color:var(--cream)]"}`}
                    >
                      <div
                        className={`text-xs uppercase tracking-[0.2em] ${b.accent ? "text-[color:var(--gold)]" : "text-[color:var(--gold-deep)]"}`}
                      >
                        {b.label}
                      </div>
                      <p
                        className={`mt-3 text-sm leading-relaxed ${b.accent ? "text-white/85" : "text-foreground"}`}
                      >
                        {b.value}
                      </p>
                    </div>
                  ))}
                </div>
              </motion.article>
            </Reveal>
          ))}
        </div>
      </section>

      {/* INDUSTRY DISTRIBUTION */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24">
          <SectionTitle
            eyebrow={text("cases.industries.eyebrow")}
            title={text("cases.industries.title")}
            align="center"
          />
          <div className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {industries.map((ind, i) => (
              <Reveal key={ind.name} delay={i * 0.04}>
                <div className="rounded-2xl border border-border bg-background p-6 shadow-card">
                  <TrendingUp className="h-5 w-5 text-[color:var(--gold)]" />
                  <div className="mt-4 font-display text-base">
                    {text(`services.industries.${i}.name`, ind.name)}
                  </div>
                  <div className="mt-1 text-sm text-[color:var(--gold-deep)]">
                    {text(`services.industries.${i}.count`, ind.count)}
                  </div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* CLIENT QUOTE BAND */}
      <section className="bg-navy-gradient relative overflow-hidden text-white">
        <div className="absolute inset-0 opacity-20">
          <div className="absolute -left-40 top-20 h-96 w-96 rounded-full bg-[color:var(--gold)]/30 blur-3xl" />
        </div>
        <div className="container-px relative mx-auto max-w-4xl py-24 text-center">
          <Reveal>
            <Quote className="mx-auto h-12 w-12 text-[color:var(--gold)]" />
            <p className="mt-8 font-display text-2xl leading-relaxed md:text-3xl">
              “{text("about.testimonials.0.text", testimonials[0].text)}”
            </p>
            <div className="mt-8">
              <div className="font-display text-lg text-[color:var(--gold)]">
                {text("about.testimonials.0.name", testimonials[0].name)}
              </div>
              <div className="text-sm text-white/60">
                {text("about.testimonials.0.role", testimonials[0].role)}
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* SUCCESS METRICS */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <SectionTitle
          eyebrow={text("cases.metrics.eyebrow")}
          title={text("cases.metrics.title")}
          align="center"
        />
        <div className="mt-14 grid gap-6 md:grid-cols-3">
          {[
            { value: "92%", label: "Yutuq darajasi", text: "Sud va arbitraj jarayonlarida" },
            { value: "4.2 oy", label: "O'rtacha muddat", text: "Standart ishlar uchun" },
            { value: "$45M+", label: "Mijozga foyda", text: "So'nggi 5 yilda" },
          ].map((m, i) => (
            <Reveal key={m.label} delay={i * 0.08}>
              <motion.div
                whileHover={{ y: -4 }}
                className="rounded-3xl border border-border bg-card p-8 text-center shadow-card transition-shadow hover:shadow-elegant"
              >
                <div className="font-display text-5xl text-[color:var(--gold-deep)]">
                  {text(`cases.metrics.${i}.value`, m.value)}
                </div>
                <div className="mt-3 font-display text-lg">
                  {text(`cases.metrics.${i}.label`, m.label)}
                </div>
                <p className="mt-2 text-sm text-muted-foreground">
                  {text(`cases.metrics.${i}.text`, m.text)}
                </p>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <Reveal>
          <div className="rounded-3xl bg-[color:var(--navy)] p-10 text-white shadow-elegant md:p-16">
            <h3 className="font-display text-3xl md:text-4xl">{text("cases.cta.title")}</h3>
            <p className="mt-4 max-w-2xl text-white/70">{text("cases.cta.description")}</p>
            <Link
              to="/booking"
              className="mt-8 inline-flex items-center gap-2 rounded-full bg-[color:var(--gold)] px-7 py-3.5 text-sm font-medium text-[color:var(--navy)] hover:bg-[color:var(--gold-deep)]"
            >
              {text("global.nav.booking")} <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </Reveal>
      </section>
    </SiteLayout>
  );
}
