import { useEffect, useMemo, useState } from "react";
import { RotateCcw, Save, Search, Type } from "lucide-react";
import { saveTexts } from "@/lib/admin-api";
import { TEXT_CATALOG, TEXT_DEFAULTS } from "@/lib/texts";

type Props = {
  texts: Record<string, string>;
  reload: () => Promise<void>;
};

export function TextEditor({ texts, reload }: Props) {
  const [draft, setDraft] = useState<Record<string, string>>(() => ({
    ...TEXT_DEFAULTS,
    ...texts,
  }));
  const [baseline, setBaseline] = useState<Record<string, string>>(() => ({
    ...TEXT_DEFAULTS,
    ...texts,
  }));
  const [page, setPage] = useState("all");
  const [section, setSection] = useState("all");
  const [query, setQuery] = useState("");
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    const next = { ...TEXT_DEFAULTS, ...texts };
    setDraft(next);
    setBaseline(next);
  }, [texts]);

  const pages = useMemo(() => Array.from(new Set(TEXT_CATALOG.map((entry) => entry.page))), []);
  const sections = useMemo(
    () =>
      Array.from(
        new Set(
          TEXT_CATALOG.filter((entry) => page === "all" || entry.page === page).map(
            (entry) => entry.section,
          ),
        ),
      ),
    [page],
  );

  useEffect(() => {
    if (section !== "all" && !sections.includes(section)) setSection("all");
  }, [section, sections]);

  const visible = useMemo(() => {
    const normalized = query.trim().toLocaleLowerCase("uz");
    return TEXT_CATALOG.filter((entry) => {
      if (page !== "all" && entry.page !== page) return false;
      if (section !== "all" && entry.section !== section) return false;
      if (!normalized) return true;
      return [entry.label, entry.key, entry.defaultValue, draft[entry.key]]
        .join(" ")
        .toLocaleLowerCase("uz")
        .includes(normalized);
    });
  }, [draft, page, query, section]);

  const dirtyKeys = useMemo(
    () =>
      TEXT_CATALOG.filter((entry) => draft[entry.key] !== baseline[entry.key]).map(
        (entry) => entry.key,
      ),
    [baseline, draft],
  );
  const visibleDirty = visible.filter((entry) => dirtyKeys.includes(entry.key)).length;

  function resetEntry(key: string) {
    setDraft((current) => ({ ...current, [key]: TEXT_DEFAULTS[key] ?? "" }));
    setMessage("");
  }

  function resetVisible() {
    if (!visible.length) return;
    setDraft((current) => {
      const next = { ...current };
      visible.forEach((entry) => {
        next[entry.key] = entry.defaultValue;
      });
      return next;
    });
    setMessage(`${visible.length} ta matn standart qiymatga qaytarildi. Saqlashni unutmang.`);
  }

  async function save() {
    if (!dirtyKeys.length) return;
    setSaving(true);
    setMessage("");
    const changed = Object.fromEntries(dirtyKeys.map((key) => [key, draft[key] ?? ""]));
    try {
      await saveTexts(changed);
      await reload();
      setMessage(`${dirtyKeys.length} ta matn saqlandi va public sahifalarda yangilandi.`);
    } catch (reason) {
      setMessage(reason instanceof Error ? reason.message : "Matnlarni saqlab bo‘lmadi.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <section aria-labelledby="texts-title">
      <div className="flex flex-col justify-between gap-5 xl:flex-row xl:items-end">
        <div className="max-w-3xl">
          <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-[color:var(--gold-deep)]">
            <span className="h-px w-8 bg-[color:var(--gold)]" /> Kontent boshqaruvi
          </div>
          <h1
            id="texts-title"
            className="font-display text-3xl text-[color:var(--navy)] md:text-4xl"
          >
            Saytdagi matnlar
          </h1>
          <p className="mt-3 text-sm leading-relaxed text-muted-foreground md:text-base">
            Public sahifalardagi sarlavha, izoh, tugma va yordamchi yozuvlarni bir joydan
            tahrirlang. Bazada qiymat bo‘lmasa, katalogdagi xavfsiz standart matn ko‘rsatiladi.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="rounded-full bg-white px-3 py-2 text-muted-foreground shadow-sm">
            {TEXT_CATALOG.length} ta matn
          </span>
          <span
            className={`rounded-full px-3 py-2 font-medium ${dirtyKeys.length ? "bg-amber-100 text-amber-800" : "bg-emerald-100 text-emerald-800"}`}
          >
            {dirtyKeys.length
              ? `${dirtyKeys.length} ta saqlanmagan`
              : "Barcha o‘zgarishlar saqlangan"}
          </span>
        </div>
      </div>

      <div className="sticky top-24 z-20 mt-8 rounded-2xl border border-white/80 bg-white/95 p-4 shadow-[0_18px_55px_rgba(15,29,50,0.1)] backdrop-blur-xl">
        <div className="grid gap-3 lg:grid-cols-[1fr_220px_220px_auto]">
          <label className="relative">
            <span className="sr-only">Matn qidirish</span>
            <Search className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Kalit, nom yoki matn bo‘yicha qidiring..."
              className="w-full rounded-xl border border-border py-3 pl-11 pr-4 text-sm outline-none focus:border-[color:var(--gold)]"
            />
          </label>
          <label>
            <span className="sr-only">Sahifa</span>
            <select
              value={page}
              onChange={(event) => setPage(event.target.value)}
              className="w-full rounded-xl border border-border bg-white px-4 py-3 text-sm outline-none focus:border-[color:var(--gold)]"
            >
              <option value="all">Barcha sahifalar</option>
              {pages.map((value) => (
                <option key={value}>{value}</option>
              ))}
            </select>
          </label>
          <label>
            <span className="sr-only">Bo‘lim</span>
            <select
              value={section}
              onChange={(event) => setSection(event.target.value)}
              className="w-full rounded-xl border border-border bg-white px-4 py-3 text-sm outline-none focus:border-[color:var(--gold)]"
            >
              <option value="all">Barcha bo‘limlar</option>
              {sections.map((value) => (
                <option key={value}>{value}</option>
              ))}
            </select>
          </label>
          <button
            type="button"
            onClick={resetVisible}
            disabled={!visible.length}
            className="inline-flex items-center justify-center gap-2 rounded-xl border border-border px-4 py-3 text-sm font-medium text-[color:var(--navy)] transition hover:border-[color:var(--gold)] disabled:opacity-50"
          >
            <RotateCcw className="h-4 w-4" /> Ko‘ringanlarni tiklash
          </button>
        </div>
        <div className="mt-3 flex flex-wrap justify-between gap-2 text-xs text-muted-foreground">
          <span>
            {visible.length} ta natija{visibleDirty ? ` · ${visibleDirty} tasi o‘zgargan` : ""}
          </span>
          <span>Standartga qaytarish ham “Saqlash” bosilgandan keyin saytda aks etadi.</span>
        </div>
      </div>

      <div className="mt-6 space-y-6">
        {Array.from(new Set(visible.map((entry) => `${entry.page}|||${entry.section}`))).map(
          (group) => {
            const [groupPage, groupSection] = group.split("|||");
            const entries = visible.filter(
              (entry) => entry.page === groupPage && entry.section === groupSection,
            );
            return (
              <article
                key={group}
                className="overflow-hidden rounded-3xl border border-border bg-white shadow-card"
              >
                <header className="flex flex-wrap items-center justify-between gap-3 border-b border-border bg-[#fbfaf7] px-5 py-4 md:px-7">
                  <div className="flex items-center gap-3">
                    <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[color:var(--navy)] text-[color:var(--gold)]">
                      <Type className="h-4 w-4" />
                    </span>
                    <div>
                      <div className="text-xs text-muted-foreground">{groupPage}</div>
                      <h2 className="font-display text-lg text-[color:var(--navy)]">
                        {groupSection}
                      </h2>
                    </div>
                  </div>
                  <span className="text-xs text-muted-foreground">{entries.length} ta maydon</span>
                </header>
                <div className="divide-y divide-border">
                  {entries.map((entry) => {
                    const dirty = draft[entry.key] !== baseline[entry.key];
                    const changedFromDefault = draft[entry.key] !== entry.defaultValue;
                    const controlClass = `mt-2 w-full rounded-xl border px-4 py-3 text-sm leading-relaxed outline-none transition focus:border-[color:var(--gold)] focus:ring-4 focus:ring-[color:var(--gold)]/10 ${dirty ? "border-amber-400 bg-amber-50/40" : "border-border bg-white"}`;
                    return (
                      <div
                        key={entry.key}
                        className="grid gap-3 p-5 md:grid-cols-[minmax(0,1fr)_auto] md:p-7"
                      >
                        <label className="min-w-0 text-sm font-medium text-[color:var(--navy)]">
                          <span className="flex flex-wrap items-center gap-2">
                            {entry.label}
                            {dirty && (
                              <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-semibold text-amber-800">
                                O‘zgargan
                              </span>
                            )}
                          </span>
                          <span className="mt-1 block break-all font-mono text-[10px] font-normal text-muted-foreground">
                            {entry.key}
                          </span>
                          {entry.multiline ? (
                            <textarea
                              rows={4}
                              value={draft[entry.key] ?? ""}
                              onChange={(event) =>
                                setDraft((current) => ({
                                  ...current,
                                  [entry.key]: event.target.value,
                                }))
                              }
                              className={controlClass}
                            />
                          ) : (
                            <input
                              value={draft[entry.key] ?? ""}
                              onChange={(event) =>
                                setDraft((current) => ({
                                  ...current,
                                  [entry.key]: event.target.value,
                                }))
                              }
                              className={controlClass}
                            />
                          )}
                        </label>
                        <button
                          type="button"
                          onClick={() => resetEntry(entry.key)}
                          disabled={!changedFromDefault}
                          title="Standart matnga qaytarish"
                          className="inline-flex h-10 items-center justify-center gap-2 self-end rounded-xl border border-border px-3 text-xs text-muted-foreground transition hover:border-[color:var(--gold)] hover:text-[color:var(--navy)] disabled:cursor-not-allowed disabled:opacity-35"
                        >
                          <RotateCcw className="h-3.5 w-3.5" /> Standart
                        </button>
                      </div>
                    );
                  })}
                </div>
              </article>
            );
          },
        )}
        {!visible.length && (
          <div className="rounded-3xl border border-dashed border-border bg-white p-12 text-center text-sm text-muted-foreground">
            Bu filterlarga mos matn topilmadi.
          </div>
        )}
      </div>

      <div className="sticky bottom-5 z-30 mt-8 flex flex-col justify-between gap-3 rounded-2xl border border-white/80 bg-[color:var(--navy)]/95 p-4 text-white shadow-[0_24px_70px_rgba(7,19,38,0.28)] backdrop-blur-xl sm:flex-row sm:items-center sm:px-6">
        <div>
          <div className="text-sm font-semibold">
            {dirtyKeys.length ? `${dirtyKeys.length} ta o‘zgarish tayyor` : "O‘zgarish yo‘q"}
          </div>
          <div
            className={`mt-0.5 text-xs ${message.toLowerCase().includes("bo‘lmadi") ? "text-red-300" : "text-white/55"}`}
          >
            {message || "O‘zgartirilgan barcha matnlar bitta so‘rovda saqlanadi."}
          </div>
        </div>
        <button
          type="button"
          onClick={save}
          disabled={saving || !dirtyKeys.length}
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-[color:var(--gold)] px-6 py-3 text-sm font-semibold text-[color:var(--navy)] transition hover:bg-[color:var(--gold-deep)] disabled:opacity-50"
        >
          <Save className="h-4 w-4" /> {saving ? "Saqlanmoqda..." : "Barcha o‘zgarishlarni saqlash"}
        </button>
      </div>
    </section>
  );
}
