import { createFileRoute, Link } from "@tanstack/react-router";
import { motion, AnimatePresence } from "framer-motion";
import { useState, useMemo } from "react";
import { Play, X, Clock, Tag, ArrowRight, Video, CheckCircle2, Star, Search } from "lucide-react";
import { SiteLayout } from "@/components/site/SiteLayout";
import { Reveal, SectionTitle } from "@/components/site/Reveal";
import { PageHero } from "@/components/site/PageHero";
import { videoStats, videoBenefits } from "@/data/site";
import { useCms, useText } from "@/lib/cms";
import heroVideos from "@/assets/hero-videos.jpg";
import { textFromRouteMatches } from "@/lib/texts";

export const Route = createFileRoute("/videos")({
  component: VideosPage,
  head: ({ matches }) => ({
    meta: [
      { title: textFromRouteMatches(matches, "videos.seo.title") },
      {
        name: "description",
        content: textFromRouteMatches(matches, "videos.seo.description"),
      },
      { property: "og:title", content: textFromRouteMatches(matches, "videos.seo.title") },
      { property: "og:image", content: heroVideos },
    ],
  }),
});

function VideosPage() {
  const { videos, settings } = useCms();
  const text = useText();
  const configuredFeaturedId = videos.find((video) => video.featured)?.id ?? videos[0]?.id ?? "";
  const [active, setActive] = useState<string | null>(null);
  const [filter, setFilter] = useState<string>("");
  const [query, setQuery] = useState("");
  const [featuredId, setFeaturedId] = useState<string>(configuredFeaturedId);

  const categories = useMemo(() => Array.from(new Set(videos.map((v) => v.category))), [videos]);

  const list = useMemo(() => {
    let l = !filter ? videos : videos.filter((v) => v.category === filter);
    if (query.trim()) {
      const q = query.toLowerCase();
      l = l.filter(
        (v) => v.title.toLowerCase().includes(q) || v.description.toLowerCase().includes(q),
      );
    }
    return l;
  }, [filter, query, videos]);

  const featured = useMemo(
    () => videos.find((v) => v.id === featuredId) ?? videos[0],
    [featuredId, videos],
  );

  return (
    <SiteLayout>
      <PageHero
        eyebrow={text("videos.hero.eyebrow")}
        image={heroVideos}
        title={
          <>
            {text("videos.hero.title_1")}{" "}
            <span className="text-gradient-gold">{text("videos.hero.title_2")}</span>
          </>
        }
        description={text("videos.hero.description")}
      >
        <div className="flex flex-wrap items-center gap-4">
          <a
            href={settings.youtube_url || "https://youtube.com"}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-full bg-[color:var(--gold)] px-6 py-3 text-sm font-medium text-[color:var(--navy)] hover:bg-[color:var(--gold-deep)]"
          >
            <Play className="h-4 w-4" /> {text("videos.hero.youtube")}
          </a>
          <Link
            to="/booking"
            className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/5 px-6 py-3 text-sm font-medium text-white backdrop-blur hover:bg-white/10"
          >
            {text("global.nav.consultation")}
          </Link>
        </div>
      </PageHero>

      {/* VIDEO STATS */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-16">
          <div className="grid grid-cols-2 gap-8 md:grid-cols-4">
            {videoStats.map((s, i) => (
              <Reveal key={s.label} delay={i * 0.05}>
                <div className="text-center">
                  <div className="font-display text-4xl text-[color:var(--gold-deep)] md:text-5xl">
                    {text(`videos.stats.${i}.value`, s.value)}
                  </div>
                  <div className="mt-2 text-xs uppercase tracking-[0.2em] text-muted-foreground">
                    {text(`videos.stats.${i}.label`, s.label)}
                  </div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* FEATURED PLAYER */}
      {featured ? (
        <section className="container-px mx-auto max-w-7xl py-16">
          <SectionTitle
            eyebrow={text("videos.featured.eyebrow")}
            title={text("videos.featured.title")}
          />
          <Reveal delay={0.1}>
            <div className="mt-12 grid gap-8 lg:grid-cols-[1.6fr_1fr]">
              <motion.div
                key={featured.id}
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.4 }}
                className="overflow-hidden rounded-3xl bg-black shadow-elegant ring-1 ring-[color:var(--gold)]/20"
              >
                <div className="aspect-video">
                  <iframe
                    key={featured.id}
                    src={`https://www.youtube.com/embed/${featured.id}?rel=0`}
                    title={featured.title}
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                    allowFullScreen
                    className="h-full w-full"
                  />
                </div>
              </motion.div>
              <div className="flex flex-col">
                <span className="inline-flex w-fit items-center gap-1.5 rounded-full bg-[color:var(--gold)]/15 px-3 py-1 text-xs font-medium uppercase tracking-wider text-[color:var(--gold-deep)]">
                  <Tag className="h-3 w-3" /> {featured.category}
                </span>
                <h3 className="mt-4 font-display text-3xl leading-tight">{featured.title}</h3>
                <p className="mt-4 text-base leading-relaxed text-muted-foreground">
                  {featured.description}
                </p>
                <div className="mt-5 flex items-center gap-3 text-sm text-muted-foreground">
                  <Clock className="h-4 w-4 text-[color:var(--gold)]" />{" "}
                  <span>
                    {text("videos.featured.duration")}: {featured.duration}
                  </span>
                </div>
                <div className="mt-8 rounded-2xl border border-border bg-card p-5">
                  <p className="text-sm font-medium">{text("videos.featured.question")}</p>
                  <p className="mt-1 text-sm text-muted-foreground">
                    {text("videos.featured.book")}
                  </p>
                  <Link
                    to="/booking"
                    className="mt-4 inline-flex items-center gap-2 rounded-full bg-[color:var(--navy)] px-5 py-2.5 text-sm font-medium text-white hover:bg-[color:var(--navy-deep)]"
                  >
                    {text("global.nav.consultation")} <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              </div>
            </div>
          </Reveal>
        </section>
      ) : (
        <section className="container-px mx-auto max-w-7xl py-20 text-center">
          <Video className="mx-auto h-12 w-12 text-[color:var(--gold)]" />
          <h2 className="mt-5 font-display text-3xl">{text("videos.empty.title")}</h2>
          <p className="mt-2 text-muted-foreground">{text("videos.empty.description")}</p>
        </section>
      )}

      {/* BENEFITS */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-20">
          <SectionTitle
            eyebrow={text("videos.benefits.eyebrow")}
            title={text("videos.benefits.title")}
            align="center"
          />
          <div className="mt-12 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {videoBenefits.map((b, i) => (
              <Reveal key={b} delay={i * 0.05}>
                <div className="flex h-full items-start gap-3 rounded-2xl border border-border bg-background p-6 shadow-card">
                  <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-[color:var(--gold)]" />
                  <span className="text-sm">{text(`videos.benefits.${i}`, b)}</span>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* SEARCH + GALLERY */}
      <section>
        <div className="container-px mx-auto max-w-7xl py-20 md:py-24">
          <SectionTitle
            eyebrow={text("videos.library.eyebrow")}
            title={text("videos.library.title")}
            description={text("videos.library.description")}
          />
          <Reveal delay={0.1}>
            <div className="mt-10 grid gap-4 md:grid-cols-[1fr_auto]">
              <div className="relative">
                <Search className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder={text("videos.library.search")}
                  className="w-full rounded-full border border-border bg-card py-3 pl-11 pr-4 text-sm outline-none transition-colors focus:border-[color:var(--gold)]"
                />
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  onClick={() => setFilter("")}
                  className={`rounded-full px-4 py-2 text-sm font-medium transition-all ${!filter ? "bg-[color:var(--navy)] text-white shadow-elegant" : "border border-border bg-card text-muted-foreground hover:border-[color:var(--gold)] hover:text-foreground"}`}
                >
                  {text("videos.all")}
                </button>
                {categories.map((c) => (
                  <button
                    key={c}
                    onClick={() => setFilter(c)}
                    className={`rounded-full px-4 py-2 text-sm font-medium transition-all ${filter === c ? "bg-[color:var(--navy)] text-white shadow-elegant" : "border border-border bg-card text-muted-foreground hover:border-[color:var(--gold)] hover:text-foreground"}`}
                  >
                    {c}
                  </button>
                ))}
              </div>
            </div>
          </Reveal>

          <div className="mt-12 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {list.map((v, i) => (
              <Reveal key={v.id} delay={i * 0.04}>
                <motion.article
                  whileHover={{ y: -6 }}
                  className={`group overflow-hidden rounded-3xl border bg-card shadow-card transition-all hover:shadow-elegant ${v.id === featured?.id ? "border-[color:var(--gold)] ring-2 ring-[color:var(--gold)]/30" : "border-border"}`}
                >
                  <button
                    type="button"
                    onClick={() => setFeaturedId(v.id)}
                    className="block w-full text-left"
                  >
                    <div className="relative aspect-video overflow-hidden bg-[color:var(--navy)]">
                      <img
                        src={`https://i.ytimg.com/vi/${v.id}/hqdefault.jpg`}
                        alt={v.title}
                        loading="lazy"
                        className="h-full w-full object-cover transition-transform duration-700 group-hover:scale-110"
                      />
                      <div className="absolute inset-0 bg-gradient-to-t from-[color:var(--navy)]/80 via-transparent to-transparent" />
                      <div className="absolute inset-0 flex items-center justify-center">
                        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-[color:var(--gold)] text-[color:var(--navy)] shadow-gold transition-transform group-hover:scale-110">
                          <Play className="ml-1 h-7 w-7 fill-current" />
                        </div>
                      </div>
                      <div className="absolute bottom-3 right-3 inline-flex items-center gap-1 rounded-full bg-black/70 px-2.5 py-1 text-xs text-white backdrop-blur">
                        <Clock className="h-3 w-3" /> {v.duration}
                      </div>
                    </div>
                    <div className="p-6">
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-[color:var(--gold)]/15 px-2.5 py-1 text-xs font-medium uppercase tracking-wider text-[color:var(--gold-deep)]">
                        <Tag className="h-3 w-3" /> {v.category}
                      </span>
                      <h3 className="mt-3 font-display text-lg leading-snug">{v.title}</h3>
                      <p className="mt-2 text-sm text-muted-foreground line-clamp-2">
                        {v.description}
                      </p>
                    </div>
                  </button>
                  <div className="border-t border-border px-6 pb-5 pt-4">
                    <button
                      type="button"
                      onClick={() => setActive(v.id)}
                      className="text-sm font-medium text-[color:var(--gold-deep)] hover:underline"
                    >
                      {text("videos.library.fullscreen")}
                    </button>
                  </div>
                </motion.article>
              </Reveal>
            ))}
          </div>

          {list.length === 0 && (
            <p className="mt-12 text-center text-muted-foreground">
              {text("videos.library.empty")}
            </p>
          )}
        </div>
      </section>

      {/* CATEGORIES SHOWCASE */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24">
          <SectionTitle
            eyebrow={text("videos.categories.eyebrow")}
            title={text("videos.categories.title")}
            align="center"
          />
          <div className="mt-14 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {categories.map((c, i) => {
              const count = videos.filter((v) => v.category === c).length;
              return (
                <Reveal key={c} delay={i * 0.05}>
                  <motion.button
                    onClick={() => setFilter(c)}
                    whileHover={{ y: -4 }}
                    className="flex w-full items-center justify-between rounded-2xl border border-border bg-background p-6 text-left shadow-card transition-shadow hover:shadow-elegant"
                  >
                    <div>
                      <Video className="h-6 w-6 text-[color:var(--gold)]" />
                      <div className="mt-3 font-display text-lg">{c}</div>
                      <div className="mt-1 text-sm text-muted-foreground">
                        {count} {text("videos.categories.suffix")}
                      </div>
                    </div>
                    <ArrowRight className="h-5 w-5 text-[color:var(--gold-deep)]" />
                  </motion.button>
                </Reveal>
              );
            })}
          </div>
        </div>
      </section>

      {/* SUBSCRIBE */}
      <section className="container-px mx-auto max-w-5xl py-24">
        <Reveal>
          <div className="overflow-hidden rounded-3xl bg-navy-gradient p-12 text-center text-white shadow-elegant">
            <Play className="mx-auto h-12 w-12 text-[color:var(--gold)]" />
            <h3 className="mt-6 font-display text-3xl md:text-4xl">
              {text("videos.subscribe.title")}
            </h3>
            <p className="mt-4 mx-auto max-w-xl text-white/70">
              {text("videos.subscribe.description")}
            </p>
            <a
              href={settings.youtube_url || "https://youtube.com"}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-8 inline-flex items-center gap-2 rounded-full bg-[color:var(--gold)] px-7 py-3.5 text-sm font-medium text-[color:var(--navy)] hover:bg-[color:var(--gold-deep)]"
            >
              {text("videos.subscribe.button")} <ArrowRight className="h-4 w-4" />
            </a>
            <div className="mt-6 inline-flex items-center gap-2 text-sm text-white/60">
              <Star className="h-4 w-4 fill-[color:var(--gold)] text-[color:var(--gold)]" />{" "}
              {text("videos.subscribe.count")}
            </div>
          </div>
        </Reveal>
      </section>

      {/* MODAL */}
      <AnimatePresence>
        {active && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setActive(null)}
            className="fixed inset-0 z-[100] flex items-center justify-center bg-black/85 p-4 backdrop-blur"
          >
            <motion.div
              initial={{ scale: 0.92, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.92, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
              className="relative w-full max-w-5xl"
            >
              <button
                onClick={() => setActive(null)}
                aria-label={text("videos.modal.close")}
                className="absolute -top-12 right-0 inline-flex h-10 w-10 items-center justify-center rounded-full bg-white/10 text-white transition-colors hover:bg-white/20"
              >
                <X className="h-5 w-5" />
              </button>
              <div className="aspect-video overflow-hidden rounded-2xl bg-black shadow-elegant">
                <iframe
                  src={`https://www.youtube.com/embed/${active}?autoplay=1&rel=0`}
                  title={text("videos.modal.title")}
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                  allowFullScreen
                  className="h-full w-full"
                />
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </SiteLayout>
  );
}
