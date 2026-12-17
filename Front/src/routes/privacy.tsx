import { createFileRoute } from "@tanstack/react-router";
import { SiteLayout } from "@/components/site/SiteLayout";
import { Reveal } from "@/components/site/Reveal";
import { useText } from "@/lib/cms";
import { textFromRouteMatches } from "@/lib/texts";

export const Route = createFileRoute("/privacy")({
  component: PrivacyPage,
  head: ({ matches }) => ({
    meta: [
      { title: textFromRouteMatches(matches, "privacy.seo.title") },
      {
        name: "description",
        content: textFromRouteMatches(matches, "privacy.seo.description"),
      },
    ],
  }),
});

function PrivacyPage() {
  const text = useText();
  return (
    <SiteLayout>
      <section className="bg-navy-gradient pt-32 text-white md:pt-40">
        <div className="container-px mx-auto max-w-4xl py-20">
          <Reveal>
            <span className="text-xs uppercase tracking-[0.3em] text-[color:var(--gold)]">
              {text("privacy.eyebrow")}
            </span>
          </Reveal>
          <Reveal delay={0.1}>
            <h1 className="mt-4 font-display text-5xl leading-tight md:text-6xl">
              {text("privacy.title_1")}{" "}
              <span className="text-gradient-gold">{text("privacy.title_2")}</span>
            </h1>
          </Reveal>
        </div>
      </section>

      <section className="container-px mx-auto max-w-3xl py-20">
        <Reveal>
          <article className="prose prose-lg max-w-none space-y-6 text-foreground">
            <p className="text-muted-foreground">{text("privacy.updated")}</p>

            <h2 className="font-display text-2xl">{text("privacy.section_1.title")}</h2>
            <p className="text-muted-foreground">{text("privacy.section_1.text")}</p>

            <h2 className="font-display text-2xl">{text("privacy.section_2.title")}</h2>
            <p className="text-muted-foreground">{text("privacy.section_2.text")}</p>

            <h2 className="font-display text-2xl">{text("privacy.section_3.title")}</h2>
            <p className="text-muted-foreground">{text("privacy.section_3.text")}</p>

            <h2 className="font-display text-2xl">{text("privacy.section_4.title")}</h2>
            <p className="text-muted-foreground">{text("privacy.section_4.text")}</p>

            <h2 className="font-display text-2xl">{text("privacy.section_5.title")}</h2>
            <p className="text-muted-foreground">{text("privacy.section_5.text")}</p>
          </article>
        </Reveal>
      </section>
    </SiteLayout>
  );
}
