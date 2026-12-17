import { createFileRoute, Link } from "@tanstack/react-router";
import { motion, AnimatePresence } from "framer-motion";
import { useState } from "react";
import {
  Mail,
  Phone,
  MapPin,
  Send,
  MessageCircle,
  Clock,
  CheckCircle2,
  Plus,
  Minus,
  Calendar,
  ArrowRight,
  Building2,
  Globe,
} from "lucide-react";
import { SiteLayout } from "@/components/site/SiteLayout";
import { Reveal, SectionTitle } from "@/components/site/Reveal";
import { PageHero } from "@/components/site/PageHero";
import { submitContact } from "@/utils/forms.functions";
import { faq, departments, offices, languages as langList } from "@/data/site";
import { useCms, useText } from "@/lib/cms";
import heroContact from "@/assets/hero-contact.jpg";
import { textFromRouteMatches } from "@/lib/texts";

export const Route = createFileRoute("/contact")({
  component: ContactPage,
  head: ({ matches }) => ({
    meta: [
      { title: textFromRouteMatches(matches, "contact.seo.title") },
      {
        name: "description",
        content: textFromRouteMatches(matches, "contact.seo.description"),
      },
      { property: "og:title", content: textFromRouteMatches(matches, "contact.seo.title") },
      { property: "og:image", content: heroContact },
    ],
  }),
});

function ContactPage() {
  const { settings, consultations: consultationTypes } = useCms();
  const text = useText();
  const contactDepartments = departments.map((department, index) => ({
    ...department,
    name: text(`contact.departments.${index}.name`, department.name),
    email:
      index === departments.length - 1
        ? settings.email
        : text(`contact.departments.${index}.email`, department.email),
    phone:
      index === departments.length - 1
        ? settings.phone
        : text(`contact.departments.${index}.phone`, department.phone),
  }));
  const contactOffices = offices.map((office, index) =>
    index === 0
      ? {
          ...office,
          city: text(`contact.offices.${index}.city`, office.city),
          address: settings.address,
          phone: settings.phone,
          hours: settings.working_hours,
        }
      : {
          ...office,
          city: text(`contact.offices.${index}.city`, office.city),
          address: text(`contact.offices.${index}.address`, office.address),
          phone: text(`contact.offices.${index}.phone`, office.phone),
          hours: text(`contact.offices.${index}.hours`, office.hours),
        },
  );
  const contactInfo = [
    { icon: Phone, label: text("contact.info.phone"), value: settings.phone },
    { icon: Mail, label: text("contact.info.email"), value: settings.email },
    { icon: MapPin, label: text("contact.info.address"), value: settings.address },
    { icon: Clock, label: text("contact.info.hours"), value: settings.working_hours },
  ];
  const [state, setState] = useState<"idle" | "loading" | "done" | "error">("idle");
  const [errorMsg, setErrorMsg] = useState("");
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setState("loading");
    setErrorMsg("");
    const fd = new FormData(e.currentTarget);
    const payload = {
      name: String(fd.get("name") || ""),
      phone: String(fd.get("phone") || ""),
      email: String(fd.get("email") || ""),
      topic: String(fd.get("topic") || ""),
      message: String(fd.get("message") || ""),
    };
    try {
      const res = await submitContact({ data: payload });
      if (res.ok) {
        setState("done");
        e.currentTarget.reset();
        setTimeout(() => setState("idle"), 5000);
      } else {
        setState("error");
        setErrorMsg(res.error || text("contact.form.error"));
      }
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "";
      setState("error");
      setErrorMsg(message && message.length < 200 ? message : text("contact.form.error"));
    }
  }

  return (
    <SiteLayout>
      <PageHero
        eyebrow={text("contact.hero.eyebrow")}
        image={heroContact}
        title={
          <>
            {text("contact.hero.title_1")}{" "}
            <span className="text-gradient-gold">{text("contact.hero.title_2")}</span>
          </>
        }
        description={text("contact.hero.description")}
      />

      {/* CONTACT FORM */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <div className="grid gap-12 lg:grid-cols-[1fr_1.2fr]">
          <div>
            <div className="space-y-5">
              {contactInfo.map((c, i) => (
                <Reveal key={c.label} delay={i * 0.05}>
                  <motion.div
                    whileHover={{ x: 4 }}
                    className="flex items-start gap-4 rounded-2xl border border-border bg-card p-5 shadow-card"
                  >
                    <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[color:var(--navy)] text-[color:var(--gold)]">
                      <c.icon className="h-5 w-5" />
                    </div>
                    <div>
                      <div className="text-xs uppercase tracking-wider text-muted-foreground">
                        {c.label}
                      </div>
                      <div className="mt-1 font-display text-lg text-foreground">{c.value}</div>
                    </div>
                  </motion.div>
                </Reveal>
              ))}
            </div>

            <Reveal delay={0.3}>
              <div className="mt-6 flex items-center gap-3 rounded-2xl bg-[color:var(--navy)] p-5 text-white">
                <MessageCircle className="h-6 w-6 text-[color:var(--gold)]" />
                <div>
                  <div className="text-xs uppercase tracking-wider text-[color:var(--gold)]">
                    {text("contact.quick.eyebrow")}
                  </div>
                  <div className="mt-1 text-sm text-white/80">
                    {text("contact.quick.prefix")} {settings.telegram_bot}
                  </div>
                </div>
              </div>
            </Reveal>

            <Reveal delay={0.35}>
              <Link
                to="/booking"
                className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-2xl border-2 border-dashed border-[color:var(--gold)]/40 bg-[color:var(--gold)]/5 p-5 text-sm font-medium text-[color:var(--gold-deep)] transition-colors hover:bg-[color:var(--gold)]/10"
              >
                <Calendar className="h-5 w-5" /> {text("contact.online_booking")}{" "}
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Reveal>
          </div>

          <Reveal delay={0.15}>
            <form
              onSubmit={onSubmit}
              className="rounded-3xl border border-border bg-card p-8 shadow-elegant md:p-10"
            >
              <h3 className="font-display text-3xl">{text("contact.form.title")}</h3>
              <p className="mt-2 text-sm text-muted-foreground">
                {text("contact.form.description")}
              </p>
              <div className="mt-8 space-y-5">
                <div className="grid gap-5 sm:grid-cols-2">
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
                </div>
                <Field
                  name="email"
                  label={text("contact.form.email_label")}
                  placeholder={text("contact.form.email_placeholder")}
                  type="email"
                />
                <Field
                  name="topic"
                  label={text("contact.form.topic_label")}
                  placeholder={text("contact.form.topic_placeholder")}
                />
                <div>
                  <label className="text-sm font-medium text-foreground">
                    {text("contact.form.message_label")}
                  </label>
                  <textarea
                    name="message"
                    rows={5}
                    required
                    placeholder={text("contact.form.message_placeholder")}
                    className="mt-2 w-full rounded-xl border border-border bg-background px-4 py-3 text-sm outline-none transition-colors focus:border-[color:var(--gold)]"
                  />
                </div>
                {state === "error" && (
                  <p className="rounded-lg bg-destructive/10 px-4 py-3 text-sm text-destructive">
                    {errorMsg}
                  </p>
                )}
                <button
                  type="submit"
                  disabled={state === "loading"}
                  className="group inline-flex w-full items-center justify-center gap-2 rounded-full bg-[color:var(--navy)] px-6 py-4 font-medium text-white transition-all hover:bg-[color:var(--navy-deep)] hover:shadow-elegant disabled:opacity-60 sm:w-auto"
                >
                  {state === "loading"
                    ? text("contact.form.loading")
                    : state === "done"
                      ? text("contact.form.done")
                      : text("contact.form.submit")}
                  {state === "done" ? (
                    <CheckCircle2 className="h-4 w-4" />
                  ) : (
                    state !== "loading" && (
                      <Send className="h-4 w-4 transition-transform group-hover:translate-x-1" />
                    )
                  )}
                </button>
              </div>
            </form>
          </Reveal>
        </div>
      </section>

      {/* DEPARTMENTS */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-24">
          <SectionTitle
            eyebrow={text("contact.departments.eyebrow")}
            title={text("contact.departments.title")}
            align="center"
          />
          <div className="mt-16 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
            {contactDepartments.map((d, i) => (
              <Reveal key={d.name} delay={i * 0.06}>
                <motion.div
                  whileHover={{ y: -4 }}
                  className="h-full rounded-2xl border border-border bg-background p-6 shadow-card transition-shadow hover:shadow-elegant"
                >
                  <h4 className="font-display text-lg">{d.name}</h4>
                  <div className="mt-4 space-y-2 text-sm">
                    <a
                      href={`mailto:${d.email}`}
                      className="flex items-center gap-2 text-muted-foreground transition-colors hover:text-[color:var(--gold-deep)]"
                    >
                      <Mail className="h-4 w-4 text-[color:var(--gold)]" /> {d.email}
                    </a>
                    <a
                      href={`tel:${d.phone.replace(/\s/g, "")}`}
                      className="flex items-center gap-2 text-muted-foreground transition-colors hover:text-[color:var(--gold-deep)]"
                    >
                      <Phone className="h-4 w-4 text-[color:var(--gold)]" /> {d.phone}
                    </a>
                  </div>
                </motion.div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* OFFICES */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <SectionTitle
          eyebrow={text("contact.offices.eyebrow")}
          title={text("contact.offices.title")}
          align="center"
        />
        <div className="mt-14 grid gap-6 md:grid-cols-3">
          {contactOffices.map((o, i) => (
            <Reveal key={o.city} delay={i * 0.06}>
              <motion.div
                whileHover={{ y: -4 }}
                className="h-full rounded-3xl border border-border bg-card p-7 shadow-card transition-shadow hover:shadow-elegant"
              >
                <Building2 className="h-7 w-7 text-[color:var(--gold)]" />
                <h3 className="mt-5 font-display text-xl">{o.city}</h3>
                <div className="mt-4 space-y-2 text-sm text-muted-foreground">
                  <div className="flex items-start gap-2">
                    <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-[color:var(--gold)]" />{" "}
                    {o.address}
                  </div>
                  <div className="flex items-start gap-2">
                    <Phone className="mt-0.5 h-4 w-4 shrink-0 text-[color:var(--gold)]" /> {o.phone}
                  </div>
                  <div className="flex items-start gap-2">
                    <Clock className="mt-0.5 h-4 w-4 shrink-0 text-[color:var(--gold)]" /> {o.hours}
                  </div>
                </div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* MAP PLACEHOLDER */}
      <section className="container-px mx-auto max-w-7xl pb-24">
        <Reveal>
          <div className="overflow-hidden rounded-3xl border border-border shadow-elegant">
            <iframe
              title={text("contact.map.title")}
              src="https://www.openstreetmap.org/export/embed.html?bbox=69.2,41.29,69.32,41.34&layer=mapnik"
              className="h-[420px] w-full"
              loading="lazy"
            />
          </div>
        </Reveal>
      </section>

      {/* LANGUAGES */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-7xl py-20">
          <SectionTitle
            eyebrow={text("contact.languages.eyebrow")}
            title={text("contact.languages.title")}
            align="center"
          />
          <div className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {langList.map((l, i) => (
              <Reveal key={l.code} delay={i * 0.05}>
                <div className="flex items-center gap-4 rounded-2xl border border-border bg-background p-5 shadow-card">
                  <Globe className="h-6 w-6 text-[color:var(--gold)]" />
                  <div>
                    <div className="font-display text-base">
                      {text(`about.languages.${i}.name`, l.name)}
                    </div>
                    <div className="text-xs text-muted-foreground">
                      {text(`about.languages.${i}.level`, l.level)}
                    </div>
                  </div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* CONSULTATION TYPES */}
      <section className="container-px mx-auto max-w-7xl py-24">
        <SectionTitle
          eyebrow={text("contact.formats.eyebrow")}
          title={text("contact.formats.title")}
          align="center"
        />
        <div className="mt-14 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
          {consultationTypes.map((c, i) => (
            <Reveal key={c.title} delay={i * 0.05}>
              <motion.div
                whileHover={{ y: -4 }}
                className="flex h-full flex-col rounded-2xl border border-border bg-card p-6 shadow-card"
              >
                <h4 className="font-display text-lg">{c.title}</h4>
                <p className="mt-2 flex-1 text-sm text-muted-foreground">{c.desc}</p>
                <div className="mt-5 border-t border-border pt-3 font-display text-[color:var(--gold-deep)]">
                  {c.price}
                </div>
              </motion.div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* FAQ */}
      <section className="bg-card">
        <div className="container-px mx-auto max-w-3xl py-24 md:py-32">
          <SectionTitle
            eyebrow={text("contact.faq.eyebrow")}
            title={text("contact.faq.title")}
            align="center"
          />
          <div className="mt-14 space-y-4">
            {faq.map((item, i) => {
              const isOpen = openFaq === i;
              return (
                <Reveal key={item.q} delay={i * 0.03}>
                  <div
                    className={`overflow-hidden rounded-2xl border bg-background transition-colors ${isOpen ? "border-[color:var(--gold)]/40" : "border-border"}`}
                  >
                    <button
                      onClick={() => setOpenFaq(isOpen ? null : i)}
                      className="flex w-full items-center justify-between gap-4 p-6 text-left"
                    >
                      <span className="font-display text-base md:text-lg">
                        {text(`shared.faq.${i}.q`, item.q)}
                      </span>
                      <div
                        className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full transition-colors ${isOpen ? "bg-[color:var(--gold)] text-[color:var(--navy)]" : "bg-[color:var(--cream)] text-[color:var(--navy)]"}`}
                      >
                        {isOpen ? <Minus className="h-4 w-4" /> : <Plus className="h-4 w-4" />}
                      </div>
                    </button>
                    <AnimatePresence initial={false}>
                      {isOpen && (
                        <motion.div
                          initial={{ height: 0, opacity: 0 }}
                          animate={{ height: "auto", opacity: 1 }}
                          exit={{ height: 0, opacity: 0 }}
                          transition={{ duration: 0.3 }}
                          className="overflow-hidden"
                        >
                          <div className="px-6 pb-6 text-sm leading-relaxed text-muted-foreground">
                            {text(`shared.faq.${i}.a`, item.a)}
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                </Reveal>
              );
            })}
          </div>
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
      <label className="text-sm font-medium text-foreground">{label}</label>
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
