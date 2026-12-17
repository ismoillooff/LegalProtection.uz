import { createFileRoute, useRouter } from "@tanstack/react-router";
import { useEffect, useState, type FormEvent } from "react";
import {
  CheckCircle2,
  ChevronRight,
  CircleDollarSign,
  Contact,
  ExternalLink,
  Gavel,
  LayoutDashboard,
  LogOut,
  Menu,
  Plus,
  Save,
  Settings,
  Share2,
  ShieldCheck,
  Sparkles,
  Trash2,
  Type,
  Video,
  WalletCards,
  X,
} from "lucide-react";
import type { CmsContent, CmsPricing, CmsSettings, CmsSocialLink } from "@/lib/cms";
import {
  createResource,
  deleteResource,
  getAdminData,
  getAdminSession,
  loginAdmin,
  logoutAdmin,
  saveSettings,
  updateResource,
} from "@/lib/admin-api";
import { TextEditor } from "@/components/admin/TextEditor";
import { FinanceEditor } from "@/components/admin/FinanceEditor";
import { SocialIcon, hasSocialIcon } from "@/components/site/SocialIcon";

const SOCIAL_PLATFORMS = [
  { value: "telegram", label: "Telegram" },
  { value: "instagram", label: "Instagram" },
  { value: "youtube", label: "YouTube" },
  { value: "facebook", label: "Facebook" },
];

const socialPlaceholder: Record<string, string> = {
  telegram: "https://t.me/kanal",
  instagram: "https://instagram.com/profil",
  youtube: "https://youtube.com/@kanal",
  facebook: "https://facebook.com/sahifa",
};

export const Route = createFileRoute("/own")({
  component: AdminPage,
  head: () => ({
    meta: [
      { title: "Sayt boshqaruvi — Legal Protection" },
      { name: "robots", content: "noindex, nofollow" },
    ],
  }),
});

type CrudResource = "cases" | "services" | "consultations" | "videos";
type Tab = "dashboard" | "settings" | "texts" | "finance" | "pricing" | CrudResource;
type Item = Record<string, unknown> & { pk?: number };
type Field = {
  name: string;
  label: string;
  type?: "text" | "textarea" | "list" | "date" | "number" | "checkbox" | "url" | "select";
  required?: boolean;
  placeholder?: string;
  options?: { value: string; label: string }[];
};

const tabs: { id: Tab; label: string; icon: typeof LayoutDashboard }[] = [
  { id: "dashboard", label: "Boshqaruv", icon: LayoutDashboard },
  { id: "settings", label: "Nom va aloqa", icon: Settings },
  { id: "texts", label: "Matnlar", icon: Type },
  { id: "finance", label: "To‘lovlar", icon: WalletCards },
  { id: "cases", label: "Ishlar", icon: Gavel },
  { id: "services", label: "Xizmatlar", icon: ShieldCheck },
  { id: "pricing", label: "Tariflar", icon: CircleDollarSign },
  { id: "consultations", label: "Konsultatsiya", icon: Contact },
  { id: "videos", label: "Videolar", icon: Video },
];

const resourceMeta: Record<
  CrudResource,
  { title: string; description: string; fields: Field[]; empty: Item }
> = {
  services: {
    title: "Yuridik xizmatlar",
    description: "/services va bosh sahifadagi xizmat kartalarini qo‘shing yoki tahrirlang.",
    fields: [
      { name: "slug", label: "Slug", required: true, placeholder: "Masalan: korporativ-huquq" },
      {
        name: "icon",
        label: "Ikonka",
        required: true,
        placeholder: "Gavel, Building2, Users, Briefcase, Home, FileSignature yoki Scale",
      },
      { name: "name", label: "Xizmat nomi", required: true },
      { name: "short", label: "Qisqa tavsif", type: "textarea", required: true },
      {
        name: "details",
        label: "Xizmat bandlari (har qatorda bittadan)",
        type: "list",
        required: true,
      },
      { name: "sort_order", label: "Tartib", type: "number" },
      { name: "is_active", label: "Saytda ko‘rsatish", type: "checkbox" },
    ],
    empty: {
      slug: "",
      icon: "Scale",
      name: "",
      short: "",
      details: [],
      sort_order: 0,
      is_active: true,
    },
  },
  cases: {
    title: "Amaliy ishlar",
    description: "/cases sahifasidagi ishlarni qo‘shing, tahrirlang yoki o‘chiring.",
    fields: [
      { name: "title", label: "Ish nomi", required: true },
      { name: "category", label: "Kategoriya", required: true },
      { name: "problem", label: "Muammo", type: "textarea", required: true },
      { name: "solution", label: "Yechim", type: "textarea", required: true },
      { name: "result", label: "Natija", type: "textarea", required: true },
      { name: "date", label: "Sana", type: "date", required: true },
      { name: "duration", label: "Davomiyligi", required: true, placeholder: "Masalan: 4 oy" },
      { name: "sort_order", label: "Tartib", type: "number" },
      { name: "is_active", label: "Saytda ko‘rsatish", type: "checkbox" },
    ],
    empty: {
      title: "",
      category: "",
      problem: "",
      solution: "",
      result: "",
      date: "",
      duration: "",
      sort_order: 0,
      is_active: true,
    },
  },
  consultations: {
    title: "Konsultatsiya narxlari",
    description: "Konsultatsiya formatlari va ularning narxlarini tahrirlang.",
    fields: [
      { name: "title", label: "Format nomi", required: true },
      { name: "desc", label: "Tavsif", type: "textarea", required: true },
      { name: "price", label: "Narx", required: true },
      { name: "sort_order", label: "Tartib", type: "number" },
      { name: "is_active", label: "Saytda ko‘rsatish", type: "checkbox" },
    ],
    empty: { title: "", desc: "", price: "", sort_order: 0, is_active: true },
  },
  videos: {
    title: "YouTube videolar",
    description: "/videos sahifasiga YouTube havolasi orqali video qo‘shing.",
    fields: [
      {
        name: "youtube_url",
        label: "YouTube havolasi yoki video ID",
        required: true,
        placeholder: "https://youtu.be/...",
      },
      { name: "title", label: "Video nomi", required: true },
      { name: "category", label: "Kategoriya", required: true },
      { name: "duration", label: "Davomiyligi", placeholder: "08:42" },
      { name: "description", label: "Tavsif", type: "textarea" },
      { name: "featured", label: "Tanlangan video sifatida ko‘rsatish", type: "checkbox" },
      { name: "sort_order", label: "Tartib", type: "number" },
      { name: "is_active", label: "Saytda ko‘rsatish", type: "checkbox" },
    ],
    empty: {
      youtube_url: "",
      title: "",
      category: "",
      duration: "",
      description: "",
      featured: false,
      sort_order: 0,
      is_active: true,
    },
  },
};

function Login({ onSuccess }: { onSuccess: (username: string) => void }) {
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError("");
    const form = new FormData(event.currentTarget);
    try {
      const session = await loginAdmin(String(form.get("username")), String(form.get("password")));
      onSuccess(session.username);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Kirish amalga oshmadi.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-gradient-to-br from-[#142239] via-[#0a1729] to-[#050d19] p-4">
      <div className="absolute -left-40 -top-40 h-[500px] w-[500px] rounded-full bg-[color:var(--gold)]/10 blur-3xl" />
      <div className="absolute -bottom-48 -right-36 h-[560px] w-[560px] rounded-full bg-blue-500/10 blur-3xl" />
      <div className="absolute inset-0 opacity-[0.035] [background-image:radial-gradient(circle_at_center,white_1px,transparent_1px)] [background-size:28px_28px]" />
      <form
        onSubmit={submit}
        className="relative w-full max-w-md rounded-[32px] border border-white/15 bg-white/95 p-8 shadow-[0_35px_100px_rgba(0,0,0,0.4)] backdrop-blur-xl md:p-10"
      >
        <div className="mx-auto flex h-24 w-24 items-center justify-center rounded-[28px] bg-[color:var(--navy)] shadow-[0_16px_40px_rgba(15,29,50,0.2)]">
          <img src="/icon-192.png" alt="Logo" className="h-20 w-20 object-contain" />
        </div>
        <div className="mt-6 text-center">
          <div className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-3 py-1 text-[10px] font-semibold uppercase tracking-widest text-emerald-700">
            <ShieldCheck className="h-3 w-3" /> Himoyalangan tizim
          </div>
          <h1 className="mt-4 font-display text-3xl text-[color:var(--navy)]">Sayt boshqaruvi</h1>
          <p className="mt-2 text-sm text-muted-foreground">Administrator hisobingizga kiring</p>
        </div>
        <label className="mt-8 block text-xs font-semibold uppercase tracking-wider text-[color:var(--navy)]">
          Login
        </label>
        <input
          name="username"
          autoComplete="username"
          required
          placeholder="Loginni kiriting"
          className="mt-2 w-full rounded-xl border border-border bg-[#fbfaf7] px-4 py-3.5 outline-none transition focus:border-[color:var(--gold)] focus:bg-white focus:ring-4 focus:ring-[color:var(--gold)]/10"
        />
        <label className="mt-5 block text-xs font-semibold uppercase tracking-wider text-[color:var(--navy)]">
          Parol
        </label>
        <input
          name="password"
          type="password"
          autoComplete="current-password"
          required
          placeholder="Parolni kiriting"
          className="mt-2 w-full rounded-xl border border-border bg-[#fbfaf7] px-4 py-3.5 outline-none transition focus:border-[color:var(--gold)] focus:bg-white focus:ring-4 focus:ring-[color:var(--gold)]/10"
        />
        {error && <p className="mt-4 rounded-xl bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        <button
          disabled={loading}
          className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[color:var(--navy)] px-6 py-3.5 font-semibold text-white shadow-lg transition hover:-translate-y-0.5 hover:bg-[color:var(--navy-deep)] disabled:translate-y-0 disabled:opacity-60"
        >
          {loading ? "Tekshirilmoqda..." : "Tizimga kirish"}
          {!loading && <ChevronRight className="h-4 w-4 text-[color:var(--gold)]" />}
        </button>
        <p className="mt-6 text-center text-[11px] leading-relaxed text-muted-foreground">
          Ushbu sahifa faqat vakolatli administratorlar uchun mo‘ljallangan.
        </p>
      </form>
    </main>
  );
}

function SettingsEditor({ data, onSaved }: { data: CmsSettings; onSaved: () => Promise<void> }) {
  const [form, setForm] = useState<CmsSettings>(data);
  const [status, setStatus] = useState("");
  useEffect(() => setForm(data), [data]);
  const fields: { key: keyof CmsSettings; label: string; type?: string }[] = [
    { key: "site_name", label: "Sayt nomi" },
    { key: "tagline", label: "Tagline" },
    { key: "phone", label: "Telefon" },
    { key: "email", label: "Email", type: "email" },
    { key: "address", label: "Manzil" },
    { key: "working_hours", label: "Ish vaqti" },
    { key: "telegram_bot", label: "Telegram bot nomi" },
    { key: "telegram_channel_id", label: "Telegram kanal ID (masalan: -1001234567890)" },
    { key: "youtube_url", label: "YouTube kanal havolasi (video sahifasi tugmasi)", type: "url" },
  ];
  async function submit(event: FormEvent) {
    event.preventDefault();
    setStatus("Saqlanmoqda...");
    try {
      await saveSettings(form);
      await onSaved();
      setStatus("Saqlandi — o‘zgarishlar saytda ko‘rinadi.");
    } catch (reason) {
      setStatus(reason instanceof Error ? reason.message : "Xatolik yuz berdi.");
    }
  }
  return (
    <section>
      <PageTitle
        title="Sayt nomi va aloqa"
        description="Bu ma’lumotlar navbar, footer va aloqa sahifasida ishlatiladi."
      />
      <form
        onSubmit={submit}
        className="mt-8 grid gap-5 rounded-3xl border border-border bg-white p-6 shadow-card md:grid-cols-2 md:p-8"
      >
        {fields.map((field) => (
          <label key={field.key} className="text-sm font-medium">
            {field.label}
            <input
              type={field.type ?? "text"}
              value={String(form[field.key] ?? "")}
              onChange={(e) => setForm({ ...form, [field.key]: e.target.value })}
              required={!["telegram_channel_id", "youtube_url"].includes(field.key)}
              className="mt-2 w-full rounded-xl border border-border px-4 py-3 font-normal outline-none focus:border-[color:var(--gold)]"
            />
          </label>
        ))}
        <div className="md:col-span-2 flex flex-wrap items-center gap-4">
          <button className="inline-flex items-center gap-2 rounded-full bg-[color:var(--navy)] px-6 py-3 font-medium text-white">
            <Save className="h-4 w-4" /> Saqlash
          </button>
          <span className="text-sm text-muted-foreground">{status}</span>
        </div>
      </form>
    </section>
  );
}

function SocialLinksManager({
  links,
  reload,
}: {
  links: CmsSocialLink[];
  reload: () => Promise<void>;
}) {
  const [rows, setRows] = useState<CmsSocialLink[]>(links);
  const [newPlatform, setNewPlatform] = useState("telegram");
  const [newUrl, setNewUrl] = useState("");
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("");

  useEffect(() => setRows(links), [links]);

  function change(pk: number, field: "platform" | "url" | "is_active", value: string | boolean) {
    setRows((current) => current.map((row) => (row.pk === pk ? { ...row, [field]: value } : row)));
    setStatus("");
  }

  async function save(row: CmsSocialLink) {
    setBusy(true);
    setStatus("");
    try {
      await updateResource("social_links", row.pk, {
        platform: row.platform,
        url: row.url,
        is_active: row.is_active,
        sort_order: row.sort_order,
      });
      await reload();
      setStatus("Saqlandi — footer yangilandi.");
    } catch (reason) {
      setStatus(reason instanceof Error ? reason.message : "Saqlab bo‘lmadi.");
    } finally {
      setBusy(false);
    }
  }

  async function remove(pk: number) {
    if (!window.confirm("Ushbu havolani o‘chirishni tasdiqlaysizmi?")) return;
    setBusy(true);
    setStatus("");
    try {
      await deleteResource("social_links", pk);
      await reload();
      setStatus("O‘chirildi.");
    } catch (reason) {
      setStatus(reason instanceof Error ? reason.message : "O‘chirib bo‘lmadi.");
    } finally {
      setBusy(false);
    }
  }

  async function add(event: FormEvent) {
    event.preventDefault();
    if (!newUrl.trim()) {
      setStatus("Havolani kiriting.");
      return;
    }
    setBusy(true);
    setStatus("");
    try {
      await createResource("social_links", {
        platform: newPlatform,
        url: newUrl.trim(),
        sort_order: rows.length,
        is_active: true,
      });
      setNewUrl("");
      await reload();
      setStatus("Qo‘shildi — footer yangilandi.");
    } catch (reason) {
      setStatus(reason instanceof Error ? reason.message : "Qo‘shib bo‘lmadi.");
    } finally {
      setBusy(false);
    }
  }

  const selectClass =
    "rounded-xl border border-border bg-white px-3 py-3 text-sm font-normal outline-none focus:border-[color:var(--gold)]";
  const inputClass =
    "w-full rounded-xl border border-border px-4 py-3 text-sm font-normal outline-none focus:border-[color:var(--gold)]";

  return (
    <section className="rounded-3xl border border-border bg-white p-6 shadow-card md:p-8">
      <div className="flex items-start gap-3">
        <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[color:var(--navy)] text-[color:var(--gold)]">
          <Share2 className="h-5 w-5" />
        </div>
        <div>
          <h2 className="font-display text-2xl text-[color:var(--navy)]">Ijtimoiy tarmoqlar</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Footer’da ko‘rinadigan Telegram, Instagram, YouTube va Facebook havolalari. Qo‘shing,
            tahrirlang yoki o‘chiring.
          </p>
        </div>
      </div>

      <div className="mt-6 space-y-3">
        {rows.map((row) => (
          <div
            key={row.pk}
            className="flex flex-col gap-3 rounded-2xl border border-border bg-[#fbfaf7] p-4 md:flex-row md:items-center"
          >
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[color:var(--navy)] text-white">
              {hasSocialIcon(row.platform) ? (
                <SocialIcon platform={row.platform} className="h-4 w-4" />
              ) : (
                <Share2 className="h-4 w-4" />
              )}
            </div>
            <select
              value={row.platform}
              onChange={(event) => change(row.pk, "platform", event.target.value)}
              className={selectClass}
            >
              {SOCIAL_PLATFORMS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
            <input
              type="url"
              value={row.url}
              onChange={(event) => change(row.pk, "url", event.target.value)}
              placeholder={socialPlaceholder[row.platform]}
              className={`${inputClass} flex-1`}
            />
            <label className="flex items-center gap-2 whitespace-nowrap text-sm font-medium text-[color:var(--navy)]">
              <input
                type="checkbox"
                checked={row.is_active}
                onChange={(event) => change(row.pk, "is_active", event.target.checked)}
                className="h-4 w-4"
              />
              Faol
            </label>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => save(row)}
                disabled={busy}
                className="inline-flex items-center gap-2 rounded-full bg-[color:var(--navy)] px-4 py-2.5 text-sm font-medium text-white transition hover:bg-[color:var(--navy-deep)] disabled:opacity-60"
              >
                <Save className="h-4 w-4 text-[color:var(--gold)]" /> Saqlash
              </button>
              <button
                type="button"
                onClick={() => remove(row.pk)}
                disabled={busy}
                aria-label="O‘chirish"
                className="inline-flex items-center justify-center rounded-full border border-red-200 p-2.5 text-red-600 transition hover:bg-red-50 disabled:opacity-60"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          </div>
        ))}
        {rows.length === 0 && (
          <div className="rounded-2xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
            Hozircha havola yo‘q. Quyida yangi havola qo‘shing.
          </div>
        )}
      </div>

      <form
        onSubmit={add}
        className="mt-5 flex flex-col gap-3 rounded-2xl border-2 border-dashed border-[color:var(--gold)]/40 bg-[#fbf7ee] p-4 md:flex-row md:items-center"
      >
        <select
          value={newPlatform}
          onChange={(event) => setNewPlatform(event.target.value)}
          className={selectClass}
        >
          {SOCIAL_PLATFORMS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <input
          type="url"
          value={newUrl}
          onChange={(event) => setNewUrl(event.target.value)}
          placeholder={socialPlaceholder[newPlatform]}
          className={`${inputClass} flex-1`}
        />
        <button
          type="submit"
          disabled={busy}
          className="inline-flex items-center justify-center gap-2 rounded-full bg-[color:var(--gold)] px-5 py-3 text-sm font-semibold text-[color:var(--navy)] transition hover:brightness-105 disabled:opacity-60"
        >
          <Plus className="h-4 w-4" /> Qo‘shish
        </button>
      </form>

      {status && <p className="mt-4 text-sm text-muted-foreground">{status}</p>}
    </section>
  );
}

function PageTitle({ title, description }: { title: string; description: string }) {
  return (
    <div className="max-w-3xl">
      <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-[color:var(--gold-deep)]">
        <span className="h-px w-8 bg-[color:var(--gold)]" /> Admin panel
      </div>
      <h1 className="font-display text-3xl leading-tight text-[color:var(--navy)] md:text-4xl">
        {title}
      </h1>
      <p className="mt-3 text-sm leading-relaxed text-muted-foreground md:text-base">
        {description}
      </p>
    </div>
  );
}

function PricingEditor({ data, reload }: { data: CmsPricing[]; reload: () => Promise<void> }) {
  const [plans, setPlans] = useState(data);
  const [status, setStatus] = useState<"idle" | "saving" | "saved" | "error">("idle");
  const [message, setMessage] = useState("");

  useEffect(() => setPlans(data), [data]);

  function change(pk: number, field: "price" | "suffix", value: string) {
    setPlans((current) =>
      current.map((plan) => (plan.pk === pk ? { ...plan, [field]: value } : plan)),
    );
    setStatus("idle");
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStatus("saving");
    setMessage("");
    try {
      await Promise.all(
        plans.map((plan) =>
          updateResource("pricing", plan.pk, { price: plan.price, suffix: plan.suffix }),
        ),
      );
      await reload();
      setStatus("saved");
      setMessage("Narxlar saqlandi va saytda yangilandi.");
    } catch (reason) {
      setStatus("error");
      setMessage(reason instanceof Error ? reason.message : "Narxlarni saqlab bo‘lmadi.");
    }
  }

  return (
    <section>
      <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
        <PageTitle
          title="Xizmatlar narxi"
          description="Faqat tarif narxlarini o‘zgartiring. Tarif nomi, tavsifi va imkoniyatlari saytdagi mavjud ko‘rinishda saqlanadi."
        />
        <div className="inline-flex w-fit items-center gap-2 rounded-full border border-emerald-200 bg-emerald-50 px-4 py-2 text-xs font-medium text-emerald-700">
          <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-500" />
          Sayt bilan sinxron
        </div>
      </div>

      <form onSubmit={submit} className="mt-10">
        <div className="grid gap-7 xl:grid-cols-3 2xl:gap-8">
          {plans.map((plan) => (
            <article
              key={plan.pk}
              className={`relative flex min-h-[540px] flex-col overflow-hidden rounded-[32px] border p-7 shadow-[0_24px_70px_rgba(15,29,50,0.09)] transition-all duration-300 hover:-translate-y-1.5 hover:shadow-[0_30px_90px_rgba(15,29,50,0.14)] md:p-9 ${
                plan.highlight
                  ? "border-[color:var(--navy)] bg-gradient-to-br from-[#142239] to-[#071326] text-white"
                  : "border-[#ded8cb] bg-[#fbf7ee] text-[color:var(--navy)]"
              }`}
            >
              {plan.highlight && (
                <div className="absolute right-6 top-6 inline-flex items-center gap-1.5 rounded-full bg-[color:var(--gold)]/15 px-3 py-1.5 text-[10px] font-semibold uppercase tracking-widest text-[color:var(--gold)]">
                  <Sparkles className="h-3 w-3" /> Tavsiya
                </div>
              )}
              <h2 className="pr-20 font-display text-2xl md:text-[28px]">{plan.name}</h2>
              <p
                className={`mt-3 min-h-12 text-sm leading-relaxed md:text-[15px] ${plan.highlight ? "text-white/65" : "text-muted-foreground"}`}
              >
                {plan.description}
              </p>

              <div
                className={`mt-8 rounded-2xl border p-5 ${plan.highlight ? "border-white/10 bg-white/5" : "border-[#ded8cb] bg-white/70"}`}
              >
                <label
                  className={`text-[10px] font-semibold uppercase tracking-[0.18em] ${plan.highlight ? "text-[color:var(--gold)]" : "text-[color:var(--gold-deep)]"}`}
                >
                  Narx
                  <input
                    value={plan.price}
                    onChange={(event) => change(plan.pk, "price", event.target.value)}
                    required
                    className={`mt-2 w-full border-0 bg-transparent p-0 font-display text-3xl outline-none ring-0 md:text-4xl ${plan.highlight ? "text-[color:var(--gold)]" : "text-[color:var(--navy)]"}`}
                  />
                </label>
                <label
                  className={`mt-4 block text-[10px] font-semibold uppercase tracking-[0.18em] ${plan.highlight ? "text-white/50" : "text-muted-foreground"}`}
                >
                  Narx qo‘shimchasi
                  <input
                    value={plan.suffix}
                    onChange={(event) => change(plan.pk, "suffix", event.target.value)}
                    placeholder="Masalan: so‘m / oy"
                    className={`mt-2 w-full rounded-xl border px-4 py-3 text-sm font-normal outline-none transition focus:border-[color:var(--gold)] focus:ring-4 focus:ring-[color:var(--gold)]/10 ${plan.highlight ? "border-white/10 bg-white/5 text-white placeholder:text-white/30" : "border-[#ded8cb] bg-white text-[color:var(--navy)]"}`}
                  />
                </label>
              </div>

              <div className={`my-6 h-px ${plan.highlight ? "bg-white/10" : "bg-[#ded8cb]"}`} />
              <ul className="flex-1 space-y-3.5">
                {plan.features.map((feature) => (
                  <li
                    key={feature}
                    className={`flex items-start gap-3 text-sm leading-relaxed ${plan.highlight ? "text-white/85" : "text-[color:var(--navy)]"}`}
                  >
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[color:var(--gold)]" />
                    {feature}
                  </li>
                ))}
              </ul>
              <div
                className={`mt-7 flex items-center gap-2 rounded-xl px-4 py-3 text-xs ${plan.highlight ? "bg-white/5 text-white/55" : "bg-white/70 text-muted-foreground"}`}
              >
                <ShieldCheck className="h-4 w-4 text-[color:var(--gold)]" />
                Qolgan ma’lumotlar o‘zgartirilmaydi
              </div>
            </article>
          ))}
        </div>

        <div className="sticky bottom-6 z-20 mt-9 flex flex-col items-center justify-between gap-4 rounded-2xl border border-white/70 bg-white/92 p-5 shadow-[0_24px_70px_rgba(15,29,50,0.16)] backdrop-blur-xl sm:flex-row">
          <div className="flex items-center gap-3">
            <div
              className={`flex h-10 w-10 items-center justify-center rounded-xl ${status === "error" ? "bg-red-50 text-red-600" : "bg-emerald-50 text-emerald-600"}`}
            >
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <div className="text-sm font-semibold text-[color:var(--navy)]">
                {status === "saving" ? "Saqlanmoqda..." : "Narxlarni boshqarish"}
              </div>
              <div
                className={`text-xs ${status === "error" ? "text-red-600" : "text-muted-foreground"}`}
              >
                {message || "O‘zgarishlarni tasdiqlash uchun saqlash tugmasini bosing."}
              </div>
            </div>
          </div>
          <button
            disabled={status === "saving" || plans.length === 0}
            className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[color:var(--navy)] px-7 py-3.5 text-sm font-semibold text-white shadow-lg transition hover:-translate-y-0.5 hover:bg-[color:var(--navy-deep)] disabled:translate-y-0 disabled:opacity-60 sm:w-auto"
          >
            <Save className="h-4 w-4 text-[color:var(--gold)]" />
            {status === "saving" ? "Saqlanmoqda" : "Barcha narxlarni saqlash"}
          </button>
        </div>
      </form>
    </section>
  );
}

function ResourceEditor({
  resource,
  items,
  reload,
}: {
  resource: CrudResource;
  items: Item[];
  reload: () => Promise<void>;
}) {
  const meta = resourceMeta[resource];
  const [editing, setEditing] = useState<Item | null>(null);
  const [status, setStatus] = useState("");
  function normalized(item: Item) {
    return {
      ...item,
      ...(resource === "videos" && item.youtube_url === undefined
        ? { youtube_url: item.youtube_id ?? item.id ?? "" }
        : {}),
    };
  }
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!editing) return;
    setStatus("Saqlanmoqda...");
    const formData = new FormData(event.currentTarget);
    const payload: Item = {};
    for (const field of meta.fields) {
      const raw =
        field.type === "checkbox"
          ? formData.get(field.name) === "on"
          : String(formData.get(field.name) ?? "");
      payload[field.name] =
        field.type === "number"
          ? Number(raw)
          : field.type === "list"
            ? String(raw)
                .split("\n")
                .map((value) => value.trim())
                .filter(Boolean)
            : raw;
    }
    try {
      if (editing.pk) await updateResource(resource, editing.pk, payload);
      else await createResource(resource, payload);
      await reload();
      setEditing(null);
      setStatus("Saqlandi.");
    } catch (reason) {
      setStatus(reason instanceof Error ? reason.message : "Xatolik yuz berdi.");
    }
  }
  async function remove(pk: number) {
    if (!window.confirm("Ushbu ma’lumotni o‘chirishni tasdiqlaysizmi?")) return;
    try {
      await deleteResource(resource, pk);
      await reload();
      setEditing(null);
    } catch (reason) {
      setStatus(reason instanceof Error ? reason.message : "O‘chirilmadi.");
    }
  }
  return (
    <section>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <PageTitle title={meta.title} description={meta.description} />
        <button
          onClick={() => setEditing({ ...meta.empty })}
          className="inline-flex items-center gap-2 rounded-full bg-[color:var(--gold)] px-5 py-2.5 font-medium text-[color:var(--navy)]"
        >
          <Plus className="h-4 w-4" /> Yangi qo‘shish
        </button>
      </div>
      {editing && (
        <form
          onSubmit={submit}
          className="mt-8 rounded-3xl border-2 border-[color:var(--gold)]/40 bg-white p-6 shadow-elegant md:p-8"
        >
          <div className="flex items-center justify-between">
            <h2 className="font-display text-2xl">
              {editing.pk ? "Tahrirlash" : "Yangi ma’lumot"}
            </h2>
            <button type="button" onClick={() => setEditing(null)} aria-label="Yopish">
              <X className="h-5 w-5" />
            </button>
          </div>
          <div className="mt-6 grid gap-5 md:grid-cols-2">
            {meta.fields.map((field) => {
              const value = editing[field.name];
              if (field.type === "checkbox")
                return (
                  <label
                    key={field.name}
                    className="flex items-center gap-3 rounded-xl border border-border p-4 text-sm font-medium"
                  >
                    <input
                      name={field.name}
                      type="checkbox"
                      defaultChecked={Boolean(value)}
                      className="h-4 w-4"
                    />
                    {field.label}
                  </label>
                );
              const common = {
                name: field.name,
                required: field.required,
                defaultValue: Array.isArray(value) ? value.join("\n") : String(value ?? ""),
                placeholder: field.placeholder,
                className:
                  "mt-2 w-full rounded-xl border border-border px-4 py-3 font-normal outline-none focus:border-[color:var(--gold)]",
              };
              return (
                <label
                  key={field.name}
                  className={`text-sm font-medium ${field.type === "textarea" ? "md:col-span-2" : ""}`}
                >
                  {field.label}
                  {field.type === "textarea" || field.type === "list" ? (
                    <textarea {...common} rows={4} />
                  ) : field.type === "select" ? (
                    <select {...common}>
                      {(field.options ?? []).map((option) => (
                        <option key={option.value} value={option.value}>
                          {option.label}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <input {...common} type={field.type ?? "text"} />
                  )}
                </label>
              );
            })}
          </div>
          <div className="mt-6 flex flex-wrap items-center gap-4">
            <button className="inline-flex items-center gap-2 rounded-full bg-[color:var(--navy)] px-6 py-3 font-medium text-white">
              <Save className="h-4 w-4" /> Saqlash
            </button>
            {editing.pk && (
              <button
                type="button"
                onClick={() => remove(editing.pk!)}
                className="inline-flex items-center gap-2 rounded-full border border-red-200 px-5 py-3 text-red-700"
              >
                <Trash2 className="h-4 w-4" /> O‘chirish
              </button>
            )}
            <span className="text-sm text-muted-foreground">{status}</span>
          </div>
        </form>
      )}
      <div className="mt-8 grid gap-4">
        {items.map((item) => (
          <button
            key={Number(item.pk)}
            onClick={() => setEditing(normalized(item))}
            className="rounded-2xl border border-border bg-white p-5 text-left shadow-card transition hover:border-[color:var(--gold)]"
          >
            <div className="flex items-center justify-between gap-4">
              <div>
                <div className="font-display text-lg">
                  {String(
                    item.title ?? item.name ?? item.platform_label ?? item.platform ?? "Nomsiz",
                  )}
                </div>
                <div className="mt-1 break-all text-sm text-muted-foreground">
                  {String(item.category ?? item.price ?? item.slug ?? item.url ?? "")}
                </div>
              </div>
              <div className="flex flex-wrap justify-end gap-2">
                {Boolean(item.featured) && (
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-700">
                    <Sparkles className="h-3 w-3" /> Tanlangan video
                  </span>
                )}
                <span
                  className={`rounded-full px-3 py-1 text-xs ${item.is_active ? "bg-emerald-50 text-emerald-700" : "bg-gray-100 text-gray-600"}`}
                >
                  {item.is_active ? "Saytda faol" : "Yashirilgan"}
                </span>
              </div>
            </div>
          </button>
        ))}
        {items.length === 0 && (
          <div className="rounded-2xl border border-dashed border-border p-10 text-center text-muted-foreground">
            Hozircha ma’lumot yo‘q.
          </div>
        )}
      </div>
    </section>
  );
}

function Dashboard({ data, setTab }: { data: CmsContent; setTab: (tab: Tab) => void }) {
  const cards = [
    {
      tab: "cases" as Tab,
      label: "Ishlar",
      count: data.cases.length,
      hint: "Muvaffaqiyatli ishlar",
      icon: Gavel,
      color: "bg-blue-50 text-blue-700",
    },
    {
      tab: "services" as Tab,
      label: "Xizmatlar",
      count: data.services.length,
      hint: "Yuridik yo‘nalishlar",
      icon: ShieldCheck,
      color: "bg-amber-50 text-amber-700",
    },
    {
      tab: "pricing" as Tab,
      label: "Tariflar",
      count: data.pricing.length,
      hint: "Faol narx paketlari",
      icon: CircleDollarSign,
      color: "bg-emerald-50 text-emerald-700",
    },
    {
      tab: "consultations" as Tab,
      label: "Konsultatsiya",
      count: data.consultations.length,
      hint: "Murojaat formatlari",
      icon: Contact,
      color: "bg-violet-50 text-violet-700",
    },
    {
      tab: "videos" as Tab,
      label: "Videolar",
      count: data.videos.length,
      hint: "YouTube materiallar",
      icon: Video,
      color: "bg-rose-50 text-rose-700",
    },
  ];
  return (
    <section>
      <div className="relative overflow-hidden rounded-[32px] bg-gradient-to-br from-[#142239] via-[#0e1c31] to-[#071326] p-7 text-white shadow-[0_24px_80px_rgba(7,19,38,0.2)] md:p-10">
        <div className="absolute -right-24 -top-24 h-72 w-72 rounded-full bg-[color:var(--gold)]/10 blur-3xl" />
        <div className="absolute -bottom-32 right-1/3 h-64 w-64 rounded-full bg-blue-400/10 blur-3xl" />
        <div className="relative max-w-3xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs text-[color:var(--gold)] backdrop-blur">
            <Sparkles className="h-3.5 w-3.5" /> Sayt boshqaruv markazi
          </div>
          <h1 className="mt-5 font-display text-3xl leading-tight md:text-5xl">
            Xush kelibsiz, {data.settings.site_name}
          </h1>
          <p className="mt-4 max-w-2xl text-sm leading-relaxed text-white/65 md:text-base">
            Sayt kontenti, xizmat narxlari va aloqa ma’lumotlarini bitta xavfsiz panel orqali
            boshqaring.
          </p>
        </div>
      </div>
      <div className="mt-7 grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map((card) => (
          <button
            key={card.tab}
            onClick={() => setTab(card.tab)}
            className="group rounded-3xl border border-white/80 bg-white p-6 text-left shadow-[0_14px_45px_rgba(15,29,50,0.07)] transition-all hover:-translate-y-1 hover:border-[color:var(--gold)] hover:shadow-[0_20px_60px_rgba(15,29,50,0.12)]"
          >
            <div className="flex items-start justify-between">
              <div
                className={`flex h-12 w-12 items-center justify-center rounded-2xl ${card.color}`}
              >
                <card.icon className="h-5 w-5" />
              </div>
              <ChevronRight className="h-5 w-5 text-muted-foreground transition-transform group-hover:translate-x-1 group-hover:text-[color:var(--gold-deep)]" />
            </div>
            <div className="mt-6 font-display text-4xl text-[color:var(--navy)]">{card.count}</div>
            <div className="mt-2 text-sm font-semibold text-[color:var(--navy)]">{card.label}</div>
            <div className="mt-1 text-xs text-muted-foreground">{card.hint}</div>
          </button>
        ))}
      </div>
      <div className="mt-7 grid gap-5 lg:grid-cols-[1.4fr_1fr]">
        <div className="relative overflow-hidden rounded-3xl border border-[#ded8cb] bg-[#fbf7ee] p-7">
          <div className="absolute -right-10 -top-10 h-36 w-36 rounded-full bg-[color:var(--gold)]/10 blur-2xl" />
          <div className="relative flex items-start gap-4">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-[color:var(--navy)] text-[color:var(--gold)]">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <h2 className="font-display text-xl text-[color:var(--navy)]">
                O‘zgarishlar avtomatik e’lon qilinadi
              </h2>
              <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
                Saqlangan nom, aloqa, ishlar, narxlar va videolar public sahifalarda darhol
                yangilanadi.
              </p>
            </div>
          </div>
        </div>
        <button
          onClick={() => setTab("pricing")}
          className="group flex items-center justify-between rounded-3xl bg-[color:var(--gold)] p-7 text-left text-[color:var(--navy)] shadow-[0_14px_45px_rgba(199,149,59,0.2)] transition hover:-translate-y-1"
        >
          <div>
            <div className="text-xs font-semibold uppercase tracking-widest opacity-60">
              Tezkor amal
            </div>
            <div className="mt-2 font-display text-2xl">Narxlarni yangilash</div>
          </div>
          <CircleDollarSign className="h-9 w-9 transition-transform group-hover:scale-110" />
        </button>
      </div>
    </section>
  );
}

function AdminPage() {
  const router = useRouter();
  const [checking, setChecking] = useState(true);
  const [username, setUsername] = useState("");
  const [data, setData] = useState<CmsContent | null>(null);
  const [tab, setTab] = useState<Tab>("dashboard");
  const [mobile, setMobile] = useState(false);
  const [fatal, setFatal] = useState("");
  async function reload() {
    const next = await getAdminData();
    setData(next);
    await router.invalidate();
  }
  useEffect(() => {
    getAdminSession()
      .then(async (session) => {
        if (session.authenticated) {
          setUsername(session.username);
          const next = await getAdminData();
          setData(next);
        }
      })
      .catch((reason) =>
        setFatal(reason instanceof Error ? reason.message : "Server bilan aloqa yo‘q."),
      )
      .finally(() => setChecking(false));
  }, []);
  async function loggedIn(name: string) {
    setUsername(name);
    await reload();
  }
  async function signOut() {
    await logoutAdmin();
    setUsername("");
    setData(null);
  }
  const content = (() => {
    if (!data) return null;
    if (tab === "dashboard") return <Dashboard data={data} setTab={setTab} />;
    if (tab === "settings")
      return (
        <div className="space-y-10">
          <SettingsEditor data={data.settings} onSaved={reload} />
          <SocialLinksManager links={data.social_links ?? []} reload={reload} />
        </div>
      );
    if (tab === "texts") return <TextEditor texts={data.texts ?? {}} reload={reload} />;
    if (tab === "finance") return <FinanceEditor />;
    if (tab === "pricing") return <PricingEditor data={data.pricing} reload={reload} />;
    const list = tab === "consultations" ? data.consultations : data[tab];
    return <ResourceEditor resource={tab} items={list as unknown as Item[]} reload={reload} />;
  })();
  if (checking)
    return (
      <div className="flex min-h-screen items-center justify-center bg-[color:var(--navy-deep)] text-white">
        Tekshirilmoqda...
      </div>
    );
  if (!username)
    return (
      <>
        <Login onSuccess={loggedIn} />
        {fatal && (
          <div className="fixed bottom-4 left-1/2 -translate-x-1/2 rounded-xl bg-red-600 px-4 py-2 text-sm text-white">
            {fatal}
          </div>
        )}
      </>
    );
  return (
    <div className="min-h-screen bg-[#f4f2ed]">
      <header className="sticky top-0 z-40 border-b border-black/5 bg-white/92 text-[color:var(--navy)] shadow-[0_5px_25px_rgba(15,29,50,0.05)] backdrop-blur-xl">
        <div className="flex h-20 w-full items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[color:var(--navy)] shadow-md">
              <img src="/icon-192.png" alt="Logo" className="h-11 w-11 object-contain" />
            </div>
            <div>
              <div className="font-display text-xl leading-tight">{data?.settings.site_name}</div>
              <div className="text-[10px] uppercase tracking-widest text-[color:var(--gold)]">
                Boshqaruv paneli
              </div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <a
              href="/"
              target="_blank"
              rel="noreferrer"
              className="hidden items-center gap-2 rounded-xl border border-border bg-white px-4 py-2 text-sm font-medium shadow-sm transition hover:border-[color:var(--gold)] md:inline-flex"
            >
              Saytni ko‘rish <ExternalLink className="h-3.5 w-3.5" />
            </a>
            <button
              onClick={signOut}
              className="hidden items-center gap-2 rounded-xl bg-[color:var(--navy)] px-4 py-2 text-sm font-medium text-white shadow-sm transition hover:bg-[color:var(--navy-deep)] md:inline-flex"
            >
              <LogOut className="h-4 w-4 text-[color:var(--gold)]" /> Chiqish
            </button>
            <button
              onClick={() => setMobile(!mobile)}
              className="rounded-xl border border-border p-2.5 md:hidden"
            >
              <Menu className="h-5 w-5" />
            </button>
          </div>
        </div>
      </header>
      <div className="grid w-full md:grid-cols-[290px_minmax(0,1fr)]">
        <aside
          className={`${mobile ? "block" : "hidden"} fixed inset-x-0 top-20 z-30 max-h-[calc(100vh-5rem)] overflow-y-auto border-b bg-[color:var(--navy-deep)] p-4 text-white shadow-xl md:sticky md:top-20 md:block md:min-h-[calc(100vh-5rem)] md:border-b-0 md:p-6 md:shadow-[12px_0_40px_rgba(7,19,38,0.1)]`}
        >
          <div className="mb-5 rounded-2xl border border-white/10 bg-white/5 p-4">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[color:var(--gold)] font-display text-lg text-[color:var(--navy)]">
                {username.slice(0, 1).toUpperCase()}
              </div>
              <div className="min-w-0">
                <div className="truncate text-sm font-semibold">{username}</div>
                <div className="mt-0.5 flex items-center gap-1.5 text-[10px] uppercase tracking-wider text-white/45">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" /> Administrator
                </div>
              </div>
            </div>
          </div>
          <div className="mb-2 px-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-white/35">
            Asosiy menyu
          </div>
          <nav className="space-y-1.5">
            {tabs.map((item) => (
              <button
                key={item.id}
                onClick={() => {
                  setTab(item.id);
                  setMobile(false);
                }}
                className={`group flex w-full items-center gap-3 rounded-xl px-4 py-3.5 text-left text-sm font-medium transition-all ${tab === item.id ? "bg-[color:var(--gold)] text-[color:var(--navy)] shadow-[0_8px_24px_rgba(199,149,59,0.22)]" : "text-white/60 hover:bg-white/[0.07] hover:text-white"}`}
              >
                <item.icon
                  className={`h-4 w-4 ${tab === item.id ? "text-[color:var(--navy)]" : "text-white/45 group-hover:text-[color:var(--gold)]"}`}
                />
                {item.label}
                {tab === item.id && <ChevronRight className="ml-auto h-4 w-4" />}
              </button>
            ))}
          </nav>
          <div className="mt-6 border-t border-white/10 pt-5">
            <div className="flex items-center gap-2 px-3 text-xs text-white/35">
              <ShieldCheck className="h-4 w-4 text-emerald-400" /> Xavfsiz ulanish
            </div>
          </div>
          <button
            onClick={signOut}
            className="mt-3 flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-red-300 hover:bg-white/5 md:hidden"
          >
            <LogOut className="h-4 w-4" /> Chiqish
          </button>
        </aside>
        <main className="min-w-0 p-5 sm:p-7 md:p-9 lg:p-12 2xl:p-14">
          <div className="mx-auto w-full max-w-[1800px]">{content}</div>
        </main>
      </div>
    </div>
  );
}
