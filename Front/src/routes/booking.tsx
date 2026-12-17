import { createFileRoute, Link } from "@tanstack/react-router";
import { motion } from "framer-motion";
import { useState } from "react";
import { Calendar, Send, CheckCircle2, Clock, Shield, Award, MessageCircle } from "lucide-react";
import { SiteLayout } from "@/components/site/SiteLayout";
import { Reveal, SectionTitle } from "@/components/site/Reveal";
import { PageHero } from "@/components/site/PageHero";
import { bookingBenefits, bookingProcess, faq, testimonials } from "@/data/site";
import { submitBooking } from "@/utils/forms.functions";
import heroBooking from "@/assets/hero-booking.jpg";
import { useCms, useText } from "@/lib/cms";
import { textFromRouteMatches } from "@/lib/texts";

export const Route = createFileRoute("/booking")({
  component: BookingPage,
  head: ({ matches }) => ({
    meta: [
      { title: textFromRouteMatches(matches, "booking.seo.title") },
      {
        name: "description",
        content: textFromRouteMatches(matches, "booking.seo.description"),
      },
      { property: "og:title", content: textFromRouteMatches(matches, "booking.seo.title") },
      { property: "og:image", content: heroBooking },
    ],
  }),
});

const timeSlots = ["09:00", "10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00"];

function BookingPage() {
  const { services, consultations: consultationTypes } = useCms();
  const text = useText();
  const [state, setState] = useState<"idle" | "loading" | "done" | "error">("idle");
  const [errorMsg, setErrorMsg] = useState("");
  const today = new Date().toISOString().split("T")[0];

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setState("loading");
    setErrorMsg("");
    const fd = new FormData(e.currentTarget);
    const payload = {
      name: String(fd.get("name") || ""),
      phone: String(fd.get("phone") || ""),
      email: String(fd.get("email") || ""),
      service: String(fd.get("service") || ""),
      preferred_date: String(fd.get("preferred_date") || ""),
      preferred_time: String(fd.get("preferred_time") || ""),
      notes: String(fd.get("notes") || ""),
    };
    try {
      const res = await submitBooking({ data: payload });
      if (res.ok) {
        setState("done");
        e.currentTarget.reset();
      } else {
        setState("error");
        setErrorMsg(res.error || text("booking.form.error"));
      }
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "";
      setState("error");
      setErrorMsg(
        message.includes("Sana") || message.includes("kamida")
          ? message
          : text("booking.form.error"),
      );
    }
  }

  return (
    <SiteLayout>
      <PageHero
        eyebrow={text("booking.hero.eyebrow")}
        image={heroBooking}
        title={
          <>
            {text("booking.hero.title_1")}{" "}
            <span className="text-gradient-gold">{text("booking.hero.title_2")}</span>
          </>
        }
        description={text("booking.hero.description")}
      />

      {/* BENEFITS */}
      <section className="container-px mx-auto max-w-7xl py-20">
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
          {bookingBenefits.map((b, i) => (
            <Reveal key={b.title} delay={i * 0.06}>
              <motion.div
                whileHover={{ y: -4 }}
                className="rounded-2xl border border-border bg-card p-6 shadow-card"
              >
                <CheckCircle2 className="h-6 w-6 text-[color:var(--gold)]" />
                <h4 className="mt-4 font-display text-lg">
                  {text(`booking.benefits.${i}.title`, b.title)}
                </h4>
                <p className="mt-2 text-sm text-muted-foreground">
                  {text(`booking.benefits.${i}.text`, b.text)}
                </p>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* PROCESS */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-20 md:py-24">
          <SectionTitle
            eyebrow={text("booking.process.eyebrow")}
            title={text("booking.process.title")}
            align="center"
          />
          <div className="mt-14 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {bookingProcess.map((p, i) => (
              <Reveal key={p.step} delay={i * 0.07}>
                <motion.div
                  whileHover={{ y: -4 }}
                  className="relative rounded-2xl border border-border bg-background p-7 shadow-card"
                >
                  <div className="absolute right-5 top-5 font-display text-5xl text-[color:var(--gold)]/15">
                    {text(`booking.process.${i}.step`, p.step)}
                  </div>
                  <h4 className="font-display text-lg">
                    {text(`booking.process.${i}.title`, p.title)}
                  </h4>
                  <p className="mt-3 text-sm text-muted-foreground">
                    {text(`booking.process.${i}.text`, p.text)}
                  </p>
                </motion.div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* FORM */}
      <section className="container-px mx-auto max-w-5xl py-24">
        {state === "done" ? (
          <Reveal>
            <div className="rounded-3xl border border-[color:var(--gold)]/30 bg-card p-12 text-center shadow-elegant">
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ type: "spring", stiffness: 200 }}
                className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-[color:var(--gold)]/15 text-[color:var(--gold-deep)]"
              >
                <CheckCircle2 className="h-10 w-10" />
              </motion.div>
              <h2 className="mt-6 font-display text-3xl">{text("booking.success.title")}</h2>
              <p className="mt-3 text-muted-foreground">{text("booking.success.description")}</p>
              <div className="mt-8 flex flex-wrap justify-center gap-3">
                <button
                  onClick={() => setState("idle")}
                  className="rounded-full bg-[color:var(--navy)] px-6 py-3 text-sm font-medium text-white hover:bg-[color:var(--navy-deep)]"
                >
                  {text("booking.success.again")}
                </button>
                <Link
                  to="/"
                  className="rounded-full border border-border px-6 py-3 text-sm font-medium hover:bg-[color:var(--cream)]"
                >
                  {text("booking.success.home")}
                </Link>
              </div>
            </div>
          </Reveal>
        ) : (
          <Reveal>
            <form
              onSubmit={onSubmit}
              className="rounded-3xl border border-border bg-card p-8 shadow-elegant md:p-12"
            >
              <div className="flex items-center gap-3">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[color:var(--navy)] text-[color:var(--gold)]">
                  <Calendar className="h-6 w-6" />
                </div>
                <div>
                  <h2 className="font-display text-2xl">{text("booking.form.title")}</h2>
                  <p className="text-sm text-muted-foreground">{text("booking.form.required")}</p>
                </div>
              </div>
              <div className="mt-8 grid gap-5 md:grid-cols-2">
                <Field
                  name="name"
                  label={text("contact.form.name_label")}
                  placeholder={text("contact.form.name_placeholder")}
                  required
                />
                <Field
                  name="phone"
                  label={text("contact.form.phone_label")}
                  placeholder={text("contact.form.phone_placeholder")}
                  required
                />
                <Field
                  name="email"
                  type="email"
                  label={text("contact.form.email_label")}
                  placeholder={text("contact.form.email_placeholder")}
                />
                <div>
                  <label className="text-sm font-medium">
                    {text("booking.form.service_label")}
                  </label>
                  <select
                    name="service"
                    required
                    defaultValue=""
                    className="mt-2 w-full rounded-xl border border-border bg-background px-4 py-3 text-sm outline-none transition-colors focus:border-[color:var(--gold)]"
                  >
                    <option value="" disabled>
                      {text("booking.form.select")}
                    </option>
                    {services.map((service) => (
                      <option key={service.slug} value={service.name}>
                        {service.name}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-sm font-medium">{text("booking.form.date")}</label>
                  <input
                    type="date"
                    name="preferred_date"
                    min={today}
                    required
                    className="mt-2 w-full rounded-xl border border-border bg-background px-4 py-3 text-sm outline-none transition-colors focus:border-[color:var(--gold)]"
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">{text("booking.form.time")}</label>
                  <select
                    name="preferred_time"
                    required
                    defaultValue=""
                    className="mt-2 w-full rounded-xl border border-border bg-background px-4 py-3 text-sm outline-none transition-colors focus:border-[color:var(--gold)]"
                  >
                    <option value="" disabled>
                      {text("booking.form.select")}
                    </option>
                    {timeSlots.map((t, index) => (
                      <option key={t} value={t}>
                        {text(`booking.form.time_slot.${index}`, t)}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="md:col-span-2">
                  <label className="text-sm font-medium">{text("booking.form.notes")}</label>
                  <textarea
                    name="notes"
                    rows={4}
                    placeholder={text("booking.form.notes_placeholder")}
                    className="mt-2 w-full rounded-xl border border-border bg-background px-4 py-3 text-sm outline-none transition-colors focus:border-[color:var(--gold)]"
                  />
                </div>
              </div>
              {state === "error" && (
                <p className="mt-4 rounded-lg bg-destructive/10 px-4 py-3 text-sm text-destructive">
                  {errorMsg}
                </p>
              )}
              <div className="mt-8 flex flex-wrap items-center justify-between gap-4">
                <p className="inline-flex items-center gap-2 text-xs text-muted-foreground">
                  <Clock className="h-4 w-4 text-[color:var(--gold)]" />{" "}
                  {text("booking.form.confirmation")}
                </p>
                <button
                  type="submit"
                  disabled={state === "loading"}
                  className="group inline-flex items-center justify-center gap-2 rounded-full bg-[color:var(--gold)] px-7 py-3.5 font-medium text-[color:var(--navy)] hover:bg-[color:var(--gold-deep)] hover:shadow-gold disabled:opacity-60"
                >
                  {state === "loading" ? text("contact.form.loading") : text("booking.form.submit")}
                  {state !== "loading" && (
                    <Send className="h-4 w-4 transition-transform group-hover:translate-x-1" />
                  )}
                </button>
              </div>
            </form>
          </Reveal>
        )}
      </section>

      {/* CONSULTATION TYPES */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-20">
          <SectionTitle
            eyebrow={text("booking.formats.eyebrow")}
            title={text("booking.formats.title")}
            align="center"
          />
          <div className="mt-12 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {consultationTypes.map((c, i) => (
              <Reveal key={c.title} delay={i * 0.05}>
                <motion.div
                  whileHover={{ y: -4 }}
                  className="flex h-full flex-col rounded-2xl border border-border bg-background p-6 shadow-card"
                >
                  <h4 className="font-display text-base">{c.title}</h4>
                  <p className="mt-2 flex-1 text-sm text-muted-foreground">{c.desc}</p>
                  <div className="mt-4 border-t border-border pt-3 font-display text-[color:var(--gold-deep)]">
                    {c.price}
                  </div>
                </motion.div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* TRUST BAND */}
      <section className="container-px mx-auto max-w-7xl py-20">
        <div className="grid gap-6 md:grid-cols-3">
          {[
            {
              icon: Shield,
              title: text("booking.trust.0.title"),
              text: text("booking.trust.0.text"),
            },
            {
              icon: Award,
              title: text("booking.trust.1.title"),
              text: text("booking.trust.1.text"),
            },
            {
              icon: MessageCircle,
              title: text("booking.trust.2.title"),
              text: text("booking.trust.2.text"),
            },
          ].map((t, i) => (
            <Reveal key={t.title} delay={i * 0.06}>
              <motion.div
                whileHover={{ y: -4 }}
                className="flex h-full items-start gap-4 rounded-2xl border border-border bg-card p-7 shadow-card"
              >
                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[color:var(--navy)] text-[color:var(--gold)]">
                  <t.icon className="h-5 w-5" />
                </div>
                <div>
                  <div className="font-display text-lg">{t.title}</div>
                  <p className="mt-1 text-sm text-muted-foreground">{t.text}</p>
                </div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* TESTIMONIAL */}
      <section className="bg-navy-gradient text-white">
        <div className="container-px mx-auto max-w-4xl py-20 text-center">
          <Reveal>
            <p className="font-display text-2xl leading-relaxed md:text-3xl">
              “{text("about.testimonials.1.text", testimonials[1].text)}”
            </p>
            <div className="mt-8">
              <div className="font-display text-lg text-[color:var(--gold)]">
                {text("about.testimonials.1.name", testimonials[1].name)}
              </div>
              <div className="text-sm text-white/60">
                {text("about.testimonials.1.role", testimonials[1].role)}
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* FAQ */}
      <section className="container-px mx-auto max-w-3xl py-24">
        <SectionTitle
          eyebrow={text("booking.faq.eyebrow")}
          title={text("booking.faq.title")}
          align="center"
        />
        <div className="mt-12 space-y-4">
          {faq.slice(0, 5).map((f, i) => (
            <Reveal key={f.q} delay={i * 0.03}>
              <details className="group rounded-2xl border border-border bg-card p-6 shadow-card open:shadow-elegant">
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
      </section>
    </SiteLayout>
  );
}

function Field({
  name,
  label,
  placeholder,
  type = "text",
  required = false,
}: {
  name: string;
  label: string;
  placeholder: string;
  type?: string;
  required?: boolean;
}) {
  return (
    <div>
      <label className="text-sm font-medium">{label}</label>
      <input
        name={name}
        type={type}
        required={required}
        placeholder={placeholder}
        className="mt-2 w-full rounded-xl border border-border bg-background px-4 py-3 text-sm outline-none transition-colors focus:border-[color:var(--gold)]"
      />
    </div>
  );
}
