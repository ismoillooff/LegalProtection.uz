import { createFileRoute, Link } from "@tanstack/react-router";
import { motion } from "framer-motion";
import {
  ShieldCheck,
  Heart,
  Eye,
  Award,
  ArrowRight,
  Briefcase,
  Globe,
  Languages,
  Building2,
  Newspaper,
  BadgeCheck,
} from "lucide-react";
import { SiteLayout } from "@/components/site/SiteLayout";
import { Reveal, SectionTitle } from "@/components/site/Reveal";
import { PageHero } from "@/components/site/PageHero";
import {
  team,
  stats,
  achievements,
  testimonials,
  partners,
  certifications,
  languages as langList,
  news,
  expertiseAreas,
  cityBranches,
} from "@/data/site";
import aboutImg from "@/assets/about-justice.jpg";
import heroAbout from "@/assets/hero-about.jpg";
import { useText } from "@/lib/cms";
import { textFromRouteMatches } from "@/lib/texts";

export const Route = createFileRoute("/about")({
  component: AboutPage,
  head: ({ matches }) => ({
    meta: [
      { title: textFromRouteMatches(matches, "about.seo.title") },
      {
        name: "description",
        content: textFromRouteMatches(matches, "about.seo.description"),
      },
      { property: "og:title", content: textFromRouteMatches(matches, "about.seo.title") },
      { property: "og:image", content: heroAbout },
    ],
  }),
});

const values = [
  {
    icon: ShieldCheck,
    title: "Maxfiylik",
    text: "Mijoz bilan bo'lgan har qanday muloqot — qonun himoyasi ostida.",
  },
  {
    icon: Heart,
    title: "Hurmat",
    text: "Har bir mijoz va ish — bizning mas'uliyatimiz va g'amxo'rligimiz.",
  },
  {
    icon: Eye,
    title: "Shaffoflik",
    text: "Tarif, jarayon va prognoz — har bosqichda ochiq va aniq.",
  },
  { icon: Award, title: "Sifat", text: "Har bir hujjat va sud jarayoni mukammal tayyorlanadi." },
];

const milestones = [
  { year: "2009", text: "Advokatura Law Firm tashkil etilgan" },
  { year: "2014", text: "Birinchi xalqaro arbitraj ishi yutildi" },
  { year: "2018", text: "40+ advokatlik jamoasiga aylandik" },
  { year: "2021", text: "Pro bono dasturi: 10 000+ bepul konsultatsiya" },
  { year: "2024", text: "Toshkentning eng yaxshi yuridik firmasi" },
];

function AboutPage() {
  const text = useText();
  return (
    <SiteLayout>
      <PageHero
        eyebrow={text("about.hero.eyebrow")}
        image={heroAbout}
        title={
          <>
            {text("about.hero.title_1")}{" "}
            <span className="text-gradient-gold">{text("about.hero.title_2")}</span>{" "}
            {text("about.hero.title_3")}
          </>
        }
        description={text("about.hero.description")}
      />

      {/* MISSION */}
      <section className="container-px mx-auto max-w-7xl py-24 md:py-32">
        <div className="grid items-center gap-16 md:grid-cols-2">
          <Reveal>
            <div className="relative overflow-hidden rounded-2xl shadow-elegant">
              <img
                src={aboutImg}
                alt={text("home.about.image_alt")}
                loading="lazy"
                width={1280}
                height={1280}
                className="h-full w-full object-cover"
              />
            </div>
          </Reveal>
          <div>
            <SectionTitle
              eyebrow={text("about.mission.eyebrow")}
              title={text("about.mission.title")}
              description={text("about.mission.description")}
            />
            <div className="mt-12 grid grid-cols-2 gap-8">
              {stats.map((s, i) => (
                <Reveal key={s.label} delay={0.05 * i}>
                  <div>
                    <div className="font-display text-4xl text-[color:var(--gold-deep)]">
                      {text(`shared.stats.${i}.value`, s.value)}
                    </div>
                    <div className="mt-1 text-sm text-muted-foreground">
                      {text(`shared.stats.${i}.label`, s.label)}
                    </div>
                  </div>
                </Reveal>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* VALUES */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24">
          <SectionTitle
            eyebrow={text("about.values.eyebrow")}
            title={text("about.values.title")}
            align="center"
          />
          <div className="mt-16 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {values.map((v, i) => (
              <Reveal key={v.title} delay={i * 0.06}>
                <motion.div
                  whileHover={{ y: -6 }}
                  className="h-full rounded-2xl border border-border bg-background p-8 text-center shadow-card transition-shadow hover:shadow-elegant"
                >
                  <div className="mx-auto inline-flex h-16 w-16 items-center justify-center rounded-2xl bg-[color:var(--navy)] text-[color:var(--gold)]">
                    <v.icon className="h-7 w-7" />
                  </div>
                  <h3 className="mt-6 font-display text-xl">
                    {text(`about.values.${i}.title`, v.title)}
                  </h3>
                  <p className="mt-3 text-sm leading-relaxed text-muted-foreground">
                    {text(`about.values.${i}.text`, v.text)}
                  </p>
                </motion.div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* TIMELINE */}
      <section className="container-px mx-auto max-w-5xl py-24 md:py-32">
        <SectionTitle
          eyebrow={text("about.history.eyebrow")}
          title={text("about.history.title")}
          align="center"
        />
        <div className="relative mt-16">
          <div className="absolute left-1/2 top-0 hidden h-full w-px -translate-x-1/2 bg-gradient-to-b from-transparent via-[color:var(--gold)]/40 to-transparent md:block" />
          {milestones.map((m, i) => (
            <Reveal key={m.year} delay={i * 0.06}>
              <div
                className={`relative mb-8 flex flex-col gap-4 md:flex-row md:items-center ${i % 2 === 0 ? "md:justify-start" : "md:justify-end"}`}
              >
                <div
                  className={`relative w-full rounded-2xl border border-border bg-card p-6 shadow-card md:w-[45%] ${i % 2 === 0 ? "md:mr-auto" : "md:ml-auto"}`}
                >
                  <div className="font-display text-2xl text-[color:var(--gold-deep)]">
                    {text(`about.history.${i}.year`, m.year)}
                  </div>
                  <p className="mt-2 text-sm text-foreground">
                    {text(`about.history.${i}.text`, m.text)}
                  </p>
                </div>
                <div className="absolute left-1/2 hidden h-3 w-3 -translate-x-1/2 rounded-full bg-[color:var(--gold)] ring-4 ring-[color:var(--gold)]/20 md:block" />
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* TEAM */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24 md:py-32">
          <SectionTitle
            eyebrow={text("about.team.eyebrow")}
            title={text("about.team.title")}
            description={text("about.team.description")}
            align="center"
          />
          <div className="mt-16 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {team.map((m, i) => (
              <Reveal key={m.name} delay={i * 0.05}>
                <motion.article
                  whileHover={{ y: -6 }}
                  className="group relative overflow-hidden rounded-3xl border border-border bg-background p-8 shadow-card transition-shadow hover:shadow-elegant"
                >
                  <div className="absolute -right-10 -top-10 h-40 w-40 rounded-full bg-[color:var(--gold)]/10 transition-transform duration-500 group-hover:scale-150" />
                  <div className="relative">
                    <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-gradient-to-br from-[color:var(--navy)] to-[color:var(--navy-deep)] text-[color:var(--gold)] shadow-elegant">
                      <m.icon className="h-9 w-9" />
                    </div>
                    <h3 className="mt-6 font-display text-2xl">
                      {text(`about.team.${i}.name`, m.name)}
                    </h3>
                    <div className="mt-1 text-sm text-[color:var(--gold-deep)]">
                      {text(`about.team.${i}.role`, m.role)}
                    </div>
                    <p className="mt-3 text-sm text-muted-foreground">
                      {text(`about.team.${i}.field`, m.field)}
                    </p>
                    <div className="mt-6 flex items-center gap-4 border-t border-border pt-4">
                      <div className="flex items-center gap-2 text-xs text-muted-foreground">
                        <Award className="h-4 w-4 text-[color:var(--gold)]" />
                        <span>{text(`about.team.${i}.experience`, m.experience)}</span>
                      </div>
                      <div className="flex items-center gap-2 text-xs text-muted-foreground">
                        <Briefcase className="h-4 w-4 text-[color:var(--gold)]" />
                        <span>
                          {text(`about.team.${i}.cases`, m.cases)} {text("about.team.case_suffix")}
                        </span>
                      </div>
                    </div>
                  </div>
                </motion.article>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* EXPERTISE BARS */}
      <section className="container-px mx-auto max-w-5xl py-24">
        <SectionTitle
          eyebrow={text("about.expertise.eyebrow")}
          title={text("about.expertise.title")}
          align="center"
        />
        <div className="mt-14 space-y-6">
          {expertiseAreas.map((e, i) => (
            <Reveal key={e.area} delay={i * 0.05}>
              <div>
                <div className="flex items-baseline justify-between">
                  <span className="font-display text-lg">
                    {text(`about.expertise.${i}.area`, e.area)}
                  </span>
                  <span className="font-display text-xl text-[color:var(--gold-deep)]">
                    {text(`about.expertise.${i}.level`, String(e.level))}%
                  </span>
                </div>
                <div className="mt-2 h-2 overflow-hidden rounded-full bg-[color:var(--cream)]">
                  <motion.div
                    initial={{ width: 0 }}
                    whileInView={{ width: `${e.level}%` }}
                    viewport={{ once: true }}
                    transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1] }}
                    className="h-full rounded-full bg-gradient-to-r from-[color:var(--gold)] to-[color:var(--gold-deep)]"
                  />
                </div>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* ACHIEVEMENTS */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24">
          <SectionTitle
            eyebrow={text("about.achievements.eyebrow")}
            title={text("about.achievements.title")}
            align="center"
          />
          <div className="mt-16 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {achievements.map((a, i) => (
              <Reveal key={a.title} delay={i * 0.06}>
                <div className="h-full rounded-2xl border border-border bg-background p-7 shadow-card">
                  <div className="inline-flex h-12 w-12 items-center justify-center rounded-xl bg-[color:var(--gold)]/15 text-[color:var(--gold-deep)]">
                    <a.icon className="h-5 w-5" />
                  </div>
                  <div className="mt-5 text-xs uppercase tracking-[0.2em] text-muted-foreground">
                    {text(`about.achievements.${i}.year`, a.year)}
                  </div>
                  <h4 className="mt-2 font-display text-lg leading-snug">
                    {text(`about.achievements.${i}.title`, a.title)}
                  </h4>
                  <p className="mt-2 text-xs text-muted-foreground">
                    {text(`about.achievements.${i}.org`, a.org)}
                  </p>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* CERTIFICATIONS + LANGUAGES */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <div className="grid gap-12 lg:grid-cols-2">
          <Reveal>
            <div>
              <SectionTitle
                eyebrow={text("about.certifications.eyebrow")}
                title={text("about.certifications.title")}
              />
              <ul className="mt-10 space-y-4">
                {certifications.map((c, i) => (
                  <li
                    key={c}
                    className="flex items-start gap-3 rounded-xl border border-border bg-card p-4"
                  >
                    <BadgeCheck className="mt-0.5 h-5 w-5 shrink-0 text-[color:var(--gold)]" />
                    <span className="text-sm">{text(`about.certifications.${i}`, c)}</span>
                  </li>
                ))}
              </ul>
            </div>
          </Reveal>
          <Reveal delay={0.15}>
            <div>
              <SectionTitle
                eyebrow={text("about.languages.eyebrow")}
                title={text("about.languages.title")}
              />
              <div className="mt-10 grid gap-4 sm:grid-cols-2">
                {langList.map((l, i) => (
                  <div
                    key={l.code}
                    className="flex items-center gap-4 rounded-2xl border border-border bg-card p-5"
                  >
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[color:var(--navy)] font-display text-sm text-[color:var(--gold)]">
                      {text(`about.languages.${i}.code`, l.code)}
                    </div>
                    <div>
                      <div className="font-display text-base">
                        {text(`about.languages.${i}.name`, l.name)}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        {text(`about.languages.${i}.level`, l.level)}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* OFFICES / BRANCHES */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24">
          <SectionTitle
            eyebrow={text("about.geography.eyebrow")}
            title={text("about.geography.title")}
            align="center"
          />
          <div className="mt-14 grid gap-6 md:grid-cols-3 lg:grid-cols-5">
            {cityBranches.map((c, i) => (
              <Reveal key={c.city} delay={i * 0.05}>
                <motion.div
                  whileHover={{ y: -4 }}
                  className="rounded-2xl border border-border bg-background p-6 text-center shadow-card"
                >
                  <Building2 className="mx-auto h-7 w-7 text-[color:var(--gold)]" />
                  <div className="mt-4 font-display text-lg">
                    {text(`about.branches.${i}.city`, c.city)}
                  </div>
                  <div className="mt-1 text-xs text-muted-foreground">
                    {text(`about.branches.${i}.count`, c.count)}
                  </div>
                </motion.div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* PARTNERS */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <SectionTitle
          eyebrow={text("about.partners.eyebrow")}
          title={text("about.partners.title")}
          align="center"
        />
        <div className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {partners.map((p, i) => (
            <Reveal key={p} delay={i * 0.04}>
              <div className="flex items-center gap-3 rounded-2xl border border-border bg-card p-5">
                <Globe className="h-5 w-5 text-[color:var(--gold)]" />
                <span className="font-display">{text(`about.partners.${i}`, p)}</span>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* NEWS */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-5xl py-24">
          <SectionTitle eyebrow={text("about.news.eyebrow")} title={text("about.news.title")} />
          <div className="mt-12 divide-y divide-border rounded-2xl border border-border bg-background">
            {news.map((n, i) => (
              <Reveal key={n.title} delay={i * 0.04}>
                <div className="flex items-start gap-5 p-6 transition-colors hover:bg-[color:var(--cream)]">
                  <Newspaper className="mt-1 h-5 w-5 shrink-0 text-[color:var(--gold)]" />
                  <div className="flex-1">
                    <div className="text-xs uppercase tracking-[0.2em] text-muted-foreground">
                      {text(`about.news.${i}.date`, n.date)}
                    </div>
                    <div className="mt-2 font-display text-lg leading-snug">
                      {text(`about.news.${i}.title`, n.title)}
                    </div>
                  </div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* TESTIMONIALS */}
      <section className="bg-navy-gradient text-white">
        <div className="container-px mx-auto max-w-7xl py-24 md:py-32">
          <SectionTitle
            eyebrow={text("about.testimonials.eyebrow")}
            title={text("about.testimonials.title")}
            align="center"
          />
          <div className="mt-16 grid gap-6 md:grid-cols-2">
            {testimonials.map((t, i) => (
              <Reveal key={t.name} delay={i * 0.05}>
                <motion.div
                  whileHover={{ y: -4 }}
                  className="h-full rounded-2xl border border-white/10 bg-white/5 p-7 backdrop-blur-md"
                >
                  <div className="flex gap-1">
                    {Array.from({ length: t.rating }).map((_, idx) => (
                      <span key={idx} className="text-[color:var(--gold)]">
                        ★
                      </span>
                    ))}
                  </div>
                  <p className="mt-4 text-base leading-relaxed text-white/85">
                    “{text(`about.testimonials.${i}.text`, t.text)}”
                  </p>
                  <div className="mt-6 border-t border-white/10 pt-4">
                    <div className="font-display text-lg text-[color:var(--gold)]">
                      {text(`about.testimonials.${i}.name`, t.name)}
                    </div>
                    <div className="text-xs text-white/60">
                      {text(`about.testimonials.${i}.role`, t.role)}
                    </div>
                  </div>
                </motion.div>
              </Reveal>
            ))}
          </div>
          <Reveal delay={0.3}>
            <div className="mt-14 text-center">
              <Link
                to="/contact"
                className="inline-flex items-center gap-2 rounded-full bg-[color:var(--gold)] px-7 py-3.5 text-sm font-medium text-[color:var(--navy)] hover:bg-[color:var(--gold-deep)] hover:shadow-gold"
              >
                {text("about.testimonials.button")}
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </Reveal>
        </div>
      </section>

      {/* LANGUAGES CTA STRIP */}
      <section className="container-px mx-auto max-w-7xl py-20">
        <Reveal>
          <div className="flex flex-col items-center justify-between gap-6 rounded-3xl border border-border bg-card p-10 text-center md:flex-row md:text-left">
            <div className="flex items-center gap-4">
              <Languages className="h-10 w-10 text-[color:var(--gold)]" />
              <div>
                <div className="font-display text-2xl">{text("about.cta.title")}</div>
                <div className="text-sm text-muted-foreground">{text("about.cta.description")}</div>
              </div>
            </div>
            <Link
              to="/booking"
              className="inline-flex items-center gap-2 rounded-full bg-[color:var(--navy)] px-7 py-3.5 text-sm font-medium text-white hover:bg-[color:var(--navy-deep)]"
            >
              {text("global.nav.booking")}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </Reveal>
      </section>
    </SiteLayout>
  );
}
