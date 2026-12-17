import { motion, useScroll, useTransform } from "framer-motion";
import { useRef, type ReactNode } from "react";
import { Reveal } from "./Reveal";

interface PageHeroProps {
  eyebrow: string;
  title: ReactNode;
  description?: string;
  image: string;
  children?: ReactNode;
}

export function PageHero({ eyebrow, title, description, image, children }: PageHeroProps) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ["start start", "end start"],
  });
  const y = useTransform(scrollYProgress, [0, 1], [0, 140]);
  const scale = useTransform(scrollYProgress, [0, 1], [1, 1.1]);

  return (
    <section ref={ref} className="relative isolate overflow-hidden pt-32 text-white md:pt-40">
      <motion.div style={{ y, scale }} className="absolute inset-0 -z-10">
        <img
          src={image}
          alt=""
          aria-hidden
          className="h-full w-full object-cover"
          width={1920}
          height={1080}
        />
        <div className="absolute inset-0 bg-gradient-to-b from-[color:var(--navy-deep)]/85 via-[color:var(--navy)]/75 to-[color:var(--navy-deep)]/95" />
        <div className="absolute -left-40 top-20 h-96 w-96 rounded-full bg-[color:var(--gold)]/10 blur-3xl" />
        <div className="absolute -right-40 bottom-0 h-[28rem] w-[28rem] rounded-full bg-[color:var(--gold)]/5 blur-3xl" />
      </motion.div>

      <div className="container-px mx-auto max-w-7xl py-24 md:py-32">
        <Reveal>
          <div className="flex items-center gap-3">
            <div className="h-px w-12 bg-[color:var(--gold)]" />
            <span className="text-xs uppercase tracking-[0.3em] text-[color:var(--gold)]">
              {eyebrow}
            </span>
          </div>
        </Reveal>
        <Reveal delay={0.1}>
          <h1 className="mt-6 max-w-4xl font-display text-5xl leading-[1.05] md:text-7xl">
            {title}
          </h1>
        </Reveal>
        {description && (
          <Reveal delay={0.2}>
            <p className="mt-8 max-w-2xl text-lg leading-relaxed text-white/75">{description}</p>
          </Reveal>
        )}
        {children && (
          <Reveal delay={0.3}>
            <div className="mt-10">{children}</div>
          </Reveal>
        )}
      </div>
    </section>
  );
}
