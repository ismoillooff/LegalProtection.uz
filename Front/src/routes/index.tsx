import { createFileRoute, Link } from "@tanstack/react-router";
import { AnimatePresence, motion, useReducedMotion, useScroll, useTransform } from "framer-motion";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, CheckCircle2, Quote, Sparkles, Star } from "lucide-react";
import { SiteLayout } from "@/components/site/SiteLayout";
import { Reveal, SectionTitle } from "@/components/site/Reveal";
import { stats } from "@/data/site";
import { useCms, useText } from "@/lib/cms";
import { ServiceIcon } from "@/components/site/ServiceIcon";
import heroImg from "@/assets/hero-law.jpg";
import heroAbout from "@/assets/hero-about.jpg";
import heroServices from "@/assets/hero-services.jpg";
import heroCases from "@/assets/hero-cases.jpg";
import heroContact from "@/assets/hero-contact.jpg";
import aboutImg from "@/assets/about-justice.jpg";
import { textFromRouteMatches } from "@/lib/texts";

const HERO_SLIDE_DURATION = 6500;

const heroSlides = [
  { src: heroImg, position: "object-center" },
  { src: heroAbout, position: "object-center" },
  { src: heroServices, position: "object-center" },
  { src: heroCases, position: "object-center" },
  { src: heroContact, position: "object-center" },
] as const;

export const Route = createFileRoute("/")({
  component: HomePage,
  head: ({ matches }) => ({
    meta: [
      { title: textFromRouteMatches(matches, "home.seo.title") },
      {
        name: "description",
        content: textFromRouteMatches(matches, "home.seo.description"),
      },
      { property: "og:title", content: textFromRouteMatches(matches, "home.seo.title") },
      {
        property: "og:description",
        content: textFromRouteMatches(matches, "home.seo.social_description"),
      },
      { property: "og:image", content: heroImg },
      { name: "twitter:image", content: heroImg },
    ],
  }),
});

function Hero() {
  const text = useText();
  const ref = useRef<HTMLDivElement>(null);
  const [activeSlide, setActiveSlide] = useState(0);
  const shouldReduceMotion = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], [0, 180]);
  const opacity = useTransform(scrollYProgress, [0, 0.8], [1, 0]);

  useEffect(() => {
    heroSlides.slice(1).forEach(({ src }) => {
      const image = new Image();
      image.src = src;
    });
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      setActiveSlide((current) => (current + 1) % heroSlides.length);
    }, HERO_SLIDE_DURATION);

    return () => window.clearTimeout(timer);
  }, [activeSlide]);

  return (
    <section ref={ref} className="relative h-[100svh] min-h-[640px] w-full overflow-hidden">
      <motion.div style={{ y }} className="absolute inset-0">
        <AnimatePresence initial={false} mode="sync">
          <motion.div
            key={heroSlides[activeSlide].src}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{
              duration: shouldReduceMotion ? 0 : 1.6,
              ease: [0.4, 0, 0.2, 1],
            }}
            className="absolute inset-0"
          >
            <motion.img
              src={heroSlides[activeSlide].src}
              alt=""
              aria-hidden="true"
              className={`h-full w-full object-cover ${heroSlides[activeSlide].position}`}
              width={1920}
              height={1080}
              loading={activeSlide === 0 ? "eager" : "lazy"}
              fetchPriority={activeSlide === 0 ? "high" : "auto"}
              initial={shouldReduceMotion ? false : { scale: 1.02, x: 0 }}
              animate={
                shouldReduceMotion
                  ? { scale: 1, x: 0 }
                  : { scale: 1.1, x: activeSlide % 2 === 0 ? 10 : -10 }
              }
              transition={{
                duration: HERO_SLIDE_DURATION / 1000 + 1.6,
                ease: "linear",
              }}
            />
          </motion.div>
        </AnimatePresence>
        <div className="absolute inset-0 bg-gradient-to-b from-[color:var(--navy-deep)]/85 via-[color:var(--navy)]/70 to-[color:var(--navy-deep)]/95" />
      </motion.div>

      <motion.div
        style={{ opacity }}
        className="relative z-10 mx-auto flex h-full max-w-7xl items-center container-px"
      >
        <div className="max-w-3xl">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.2 }}
            className="inline-flex items-center gap-2 rounded-full border border-[color:var(--gold)]/30 bg-white/5 px-4 py-1.5 backdrop-blur-md"
          >
            <Sparkles className="h-3.5 w-3.5 text-[color:var(--gold)]" />
            <span className="text-xs uppercase tracking-[0.25em] text-[color:var(--gold-soft)]">
              {text("home.hero.eyebrow")}
            </span>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.9, delay: 0.35, ease: [0.22, 1, 0.36, 1] }}
            className="mt-7 font-display text-5xl leading-[1.05] text-white md:text-7xl lg:text-[5.5rem]"
          >
            {text("home.hero.title_1")}
            <br />
            <span className="text-gradient-gold">{text("home.hero.title_2")}</span>
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.6 }}
            className="mt-7 max-w-xl text-base leading-relaxed text-white/75 md:text-lg"
          >
            {text("home.hero.description")}
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.8 }}
            className="mt-10 flex flex-wrap items-center gap-4"
          >
            <Link
              to="/contact"
              className="group inline-flex items-center gap-2 rounded-full bg-[color:var(--gold)] px-7 py-3.5 text-sm font-medium text-[color:var(--navy)] transition-all hover:bg-[color:var(--gold-deep)] hover:shadow-gold"
            >
              {text("home.hero.free_consultation")}
              <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
            </Link>
            <Link
              to="/services"
              className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/5 px-7 py-3.5 text-sm font-medium text-white backdrop-blur-md transition-all hover:bg-white/10"
            >
              {text("home.hero.services")}
            </Link>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 1 }}
            className="mt-14 flex flex-wrap items-center gap-x-10 gap-y-4 text-sm text-white/60"
          >
            <div className="flex items-center gap-2">
              <div className="flex">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Star
                    key={i}
                    className="h-4 w-4 fill-[color:var(--gold)] text-[color:var(--gold)]"
                  />
                ))}
              </div>
              <span>{text("home.hero.rating")}</span>
            </div>
            <div className="h-4 w-px bg-white/20 hidden sm:block" />
            <div>{text("home.hero.cases")}</div>
          </motion.div>
        </div>
      </motion.div>

      <div
        className="container-px pointer-events-none absolute inset-x-0 bottom-8 z-20 mx-auto flex max-w-7xl justify-end"
        role="group"
        aria-label={text("home.hero.slides_aria")}
      >
        <div className="pointer-events-auto flex items-center gap-2 rounded-full border border-white/10 bg-[color:var(--navy-deep)]/35 px-3 py-2 backdrop-blur-md">
          {heroSlides.map((slide, index) => {
            const active = index === activeSlide;

            return (
              <button
                key={slide.src}
                type="button"
                onClick={() => setActiveSlide(index)}
                aria-label={`${index + 1}-${text("home.hero.slide_aria_suffix")}`}
                aria-current={active ? "true" : undefined}
                className="group flex h-5 items-center focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[color:var(--gold)]"
              >
                <span className="relative block h-0.5 w-7 overflow-hidden rounded-full bg-white/25 transition-colors group-hover:bg-white/45 sm:w-9">
                  {active && (
                    <motion.span
                      key={activeSlide}
                      initial={{ scaleX: shouldReduceMotion ? 1 : 0 }}
                      animate={{ scaleX: 1 }}
                      transition={{
                        duration: shouldReduceMotion ? 0 : HERO_SLIDE_DURATION / 1000,
                        ease: "linear",
                      }}
                      className="absolute inset-0 origin-left rounded-full bg-[color:var(--gold)]"
                    />
                  )}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1.4, duration: 0.8 }}
        className="absolute bottom-8 left-1/2 z-10 -translate-x-1/2"
      >
        <div className="flex h-10 w-6 items-start justify-center rounded-full border border-white/30 p-1.5">
          <motion.div
            animate={{ y: [0, 10, 0] }}
            transition={{ duration: 1.6, repeat: Infinity }}
            className="h-1.5 w-1.5 rounded-full bg-[color:var(--gold)]"
          />
        </div>
      </motion.div>
    </section>
  );
}

function StatsBand() {
  const text = useText();
  return (
    <section className="bg-navy-gradient text-white">
      <div className="container-px mx-auto max-w-7xl py-16">
        <div className="grid grid-cols-2 gap-8 md:grid-cols-4">
          {stats.map((s, i) => (
            <Reveal key={s.label} delay={i * 0.08}>
              <div className="text-center md:text-left">
                <div className="font-display text-5xl text-[color:var(--gold)] md:text-6xl">
                  {text(`shared.stats.${i}.value`, s.value)}
                </div>
                <div className="mt-2 text-sm uppercase tracking-[0.2em] text-white/60">
                  {text(`shared.stats.${i}.label`, s.label)}
                </div>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
}

function ServicesPreview() {
  const { services } = useCms();
  const text = useText();
  return (
    <section className="container-px mx-auto max-w-7xl py-24 md:py-32">
      <div className="flex flex-col items-end justify-between gap-8 md:flex-row">
        <SectionTitle
          eyebrow={text("home.services.eyebrow")}
          title={text("home.services.title")}
          description={text("home.services.description")}
        />
        <Reveal delay={0.2}>
          <Link
            to="/services"
            className="group inline-flex items-center gap-2 text-sm font-medium text-[color:var(--navy)] hover:text-[color:var(--gold-deep)]"
          >
            {text("home.services.all")}
            <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
          </Link>
        </Reveal>
      </div>

      <div className="mt-16 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {services.slice(0, 6).map((s, i) => (
          <Reveal key={s.slug} delay={i * 0.06}>
            <motion.div
              whileHover={{ y: -6 }}
              transition={{ type: "spring", stiffness: 300, damping: 20 }}
              className="group relative h-full overflow-hidden rounded-2xl border border-border bg-card p-8 shadow-card transition-shadow hover:shadow-elegant"
            >
              <div className="absolute right-0 top-0 h-32 w-32 translate-x-12 -translate-y-12 rounded-full bg-[color:var(--gold)]/10 blur-2xl transition-transform duration-500 group-hover:translate-x-6 group-hover:-translate-y-6" />
              <div className="relative">
                <div className="inline-flex h-14 w-14 items-center justify-center rounded-xl bg-[color:var(--navy)] text-[color:var(--gold)] transition-colors group-hover:bg-[color:var(--gold)] group-hover:text-[color:var(--navy)]">
                  <ServiceIcon name={s.icon} className="h-6 w-6" />
                </div>
                <h3 className="mt-6 font-display text-2xl text-foreground">{s.name}</h3>
                <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{s.short}</p>
                <div className="mt-6 inline-flex items-center gap-1.5 text-sm font-medium text-[color:var(--gold-deep)]">
                  {text("home.services.details")}
                  <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-1" />
                </div>
              </div>
            </motion.div>
          </Reveal>
        ))}
      </div>
    </section>
  );
}

function AboutSplit() {
  const text = useText();
  return (
    <section className="bg-card">
      <div className="container-px mx-auto grid max-w-7xl items-center gap-16 py-24 md:grid-cols-2 md:py-32">
        <Reveal>
          <div className="relative">
            <div className="absolute -inset-6 rounded-3xl bg-[color:var(--gold)]/10 blur-3xl" />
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
            <motion.div
              animate={{ y: [0, -10, 0] }}
              transition={{ duration: 5, repeat: Infinity, ease: "easeInOut" }}
              className="absolute -bottom-8 -right-8 hidden rounded-2xl bg-[color:var(--navy)] p-6 text-white shadow-elegant md:block"
            >
              <div className="font-display text-4xl text-[color:var(--gold)]">
                {text("home.about.experience_value")}
              </div>
              <div className="text-xs uppercase tracking-[0.2em] text-white/60">
                {text("home.about.experience")}
              </div>
            </motion.div>
          </div>
        </Reveal>

        <div>
          <SectionTitle
            eyebrow={text("home.about.eyebrow")}
            title={text("home.about.title")}
            description={text("home.about.description")}
          />
          <ul className="mt-10 space-y-4">
            {[
              text("home.about.point_1"),
              text("home.about.point_2"),
              text("home.about.point_3"),
              text("home.about.point_4"),
            ].map((t, i) => (
              <Reveal key={t} delay={0.05 * i}>
                <li className="flex items-start gap-3">
                  <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-[color:var(--gold)]" />
                  <span className="text-foreground">{t}</span>
                </li>
              </Reveal>
            ))}
          </ul>
          <Reveal delay={0.3}>
            <Link
              to="/about"
              className="mt-10 inline-flex items-center gap-2 rounded-full bg-[color:var(--navy)] px-6 py-3 text-sm font-medium text-white transition-all hover:bg-[color:var(--navy-deep)] hover:shadow-elegant"
            >
              {text("home.about.more")}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </Reveal>
        </div>
      </div>
    </section>
  );
}

function CasesPreview() {
  const { cases } = useCms();
  const text = useText();
  return (
    <section className="container-px mx-auto max-w-7xl py-24 md:py-32">
      <SectionTitle
        eyebrow={text("home.cases.eyebrow")}
        title={text("home.cases.title")}
        description={text("home.cases.description")}
        align="center"
      />
      <div className="mx-auto mt-16 grid max-w-5xl gap-6 md:grid-cols-2">
        {cases.slice(0, 2).map((c, i) => (
          <Reveal key={c.id} delay={i * 0.1}>
            <motion.div
              whileHover={{ y: -4 }}
              className="group h-full rounded-2xl border border-border bg-card p-8 shadow-card transition-shadow hover:shadow-elegant"
            >
              <div className="flex items-center gap-3">
                <span className="rounded-full bg-[color:var(--gold)]/15 px-3 py-1 text-xs font-medium uppercase tracking-wider text-[color:var(--gold-deep)]">
                  {c.category}
                </span>
                <span className="text-xs text-muted-foreground">{c.date}</span>
              </div>
              <h3 className="mt-5 font-display text-2xl leading-snug text-foreground">{c.title}</h3>
              <p className="mt-4 text-sm leading-relaxed text-muted-foreground">{c.result}</p>
              <Link
                to="/cases"
                className="mt-6 inline-flex items-center gap-2 text-sm font-medium text-[color:var(--gold-deep)]"
              >
                {text("home.cases.read")}
                <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-1" />
              </Link>
            </motion.div>
          </Reveal>
        ))}
      </div>
    </section>
  );
}

function Testimonial() {
  const text = useText();
  return (
    <section className="bg-navy-gradient relative overflow-hidden text-white">
      <div className="absolute inset-0 opacity-20">
        <div className="absolute -left-40 top-20 h-96 w-96 rounded-full bg-[color:var(--gold)]/30 blur-3xl" />
        <div className="absolute -right-40 bottom-0 h-96 w-96 rounded-full bg-[color:var(--gold)]/20 blur-3xl" />
      </div>
      <div className="container-px relative mx-auto max-w-4xl py-24 text-center md:py-32">
        <Reveal>
          <Quote className="mx-auto h-12 w-12 text-[color:var(--gold)]" />
        </Reveal>
        <Reveal delay={0.1}>
          <p className="mt-8 font-display text-2xl leading-relaxed text-white md:text-3xl">
            “{text("home.testimonial.text")}”
          </p>
        </Reveal>
        <Reveal delay={0.2}>
          <div className="mt-10">
            <div className="font-display text-lg text-[color:var(--gold)]">
              {text("home.testimonial.name")}
            </div>
            <div className="text-sm text-white/60">{text("home.testimonial.role")}</div>
          </div>
        </Reveal>
      </div>
    </section>
  );
}

function CTA() {
  const text = useText();
  return (
    <section className="container-px mx-auto max-w-7xl py-24">
      <Reveal>
        <div className="relative overflow-hidden rounded-3xl bg-[color:var(--navy)] p-10 text-white shadow-elegant md:p-16">
          <div className="absolute inset-y-0 right-0 hidden w-1/2 md:block">
            <div className="absolute right-0 top-0 h-72 w-72 rounded-full bg-[color:var(--gold)]/20 blur-3xl" />
          </div>
          <div className="relative grid items-center gap-8 md:grid-cols-[1fr_auto]">
            <div>
              <div className="text-xs uppercase tracking-[0.3em] text-[color:var(--gold)]">
                {text("home.cta.eyebrow")}
              </div>
              <h3 className="mt-4 font-display text-4xl leading-tight md:text-5xl">
                {text("home.cta.title")}
              </h3>
              <p className="mt-4 max-w-xl text-white/70">{text("home.cta.description")}</p>
            </div>
            <Link
              to="/contact"
              className="inline-flex items-center gap-2 rounded-full bg-[color:var(--gold)] px-8 py-4 font-medium text-[color:var(--navy)] transition-all hover:bg-[color:var(--gold-deep)] hover:shadow-gold"
            >
              {text("home.cta.button")}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </Reveal>
    </section>
  );
}

function HomePage() {
  return (
    <SiteLayout>
      <Hero />
      <StatsBand />
      <ServicesPreview />
      <AboutSplit />
      <CasesPreview />
      <Testimonial />
      <CTA />
    </SiteLayout>
  );
}
