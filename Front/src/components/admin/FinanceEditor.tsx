import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import {
  ArrowDownCircle,
  ArrowUpCircle,
  Banknote,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  CircleDollarSign,
  Edit3,
  Filter,
  Plus,
  ReceiptText,
  RefreshCw,
  Search,
  Trash2,
  WalletCards,
  X,
} from "lucide-react";
import {
  createFinanceEntry,
  deleteFinanceEntry,
  getFinanceData,
  updateFinanceEntry,
  type FinanceData,
  type FinanceEntry,
  type FinanceEntryInput,
  type FinancePagination,
  type FinancePayment,
  type FinanceQuery,
} from "@/lib/admin-api";

const emptyEntry: FinanceEntryInput = {
  direction: "income",
  kind: "manual",
  amount: "",
  currency: "UZS",
  description: "",
  occurred_at: "",
  details: {},
};

function money(value: string | number, currency = "UZS") {
  const amount = Number(value);
  if (!Number.isFinite(amount)) return `${value} ${currency}`;
  try {
    return new Intl.NumberFormat("uz-UZ", {
      style: "currency",
      currency,
      maximumFractionDigits: 2,
    }).format(amount);
  } catch {
    return `${new Intl.NumberFormat("uz-UZ").format(amount)} ${currency}`;
  }
}

function dateTime(value: string | null | undefined) {
  if (!value) return "—";
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? value
    : new Intl.DateTimeFormat("uz-UZ", { dateStyle: "medium", timeStyle: "short" }).format(date);
}

function badge(value: string) {
  const normalized = value.toLowerCase();
  if (["paid", "completed", "income", "success"].some((token) => normalized.includes(token)))
    return "bg-emerald-100 text-emerald-800";
  if (["cancel", "failed", "expense", "error"].some((token) => normalized.includes(token)))
    return "bg-red-100 text-red-800";
  if (["pending", "created", "waiting", "processing"].some((token) => normalized.includes(token)))
    return "bg-amber-100 text-amber-800";
  return "bg-slate-100 text-slate-700";
}

function Pagination({ data, onPage }: { data: FinancePagination; onPage: (page: number) => void }) {
  if (data.pages <= 1) return null;
  return (
    <nav
      aria-label="Sahifalash"
      className="flex flex-wrap items-center justify-between gap-3 border-t border-border px-5 py-4 text-sm"
    >
      <span className="text-muted-foreground">
        {data.total} ta yozuv · {data.page}/{data.pages}-sahifa
      </span>
      <div className="flex gap-2">
        <button
          type="button"
          aria-label="Oldingi sahifa"
          disabled={!data.has_previous}
          onClick={() => onPage(data.page - 1)}
          className="inline-flex h-9 items-center gap-1 rounded-lg border border-border px-3 font-medium disabled:opacity-40"
        >
          <ChevronLeft className="h-4 w-4" /> Oldingi
        </button>
        <button
          type="button"
          aria-label="Keyingi sahifa"
          disabled={!data.has_next}
          onClick={() => onPage(data.page + 1)}
          className="inline-flex h-9 items-center gap-1 rounded-lg border border-border px-3 font-medium disabled:opacity-40"
        >
          Keyingi <ChevronRight className="h-4 w-4" />
        </button>
      </div>
    </nav>
  );
}

function JsonBlock({ label, value }: { label: string; value: unknown }) {
  if (
    value === null ||
    value === undefined ||
    (typeof value === "object" && Object.keys(value as object).length === 0)
  )
    return null;
  return (
    <details className="rounded-xl border border-border bg-[#fbfaf7] p-4">
      <summary className="cursor-pointer text-xs font-semibold uppercase tracking-wider text-muted-foreground">
        {label}
      </summary>
      <pre className="mt-3 max-h-64 overflow-auto whitespace-pre-wrap break-all text-[11px] leading-relaxed text-[color:var(--navy)]">
        {JSON.stringify(value, null, 2)}
      </pre>
    </details>
  );
}

function PaymentDetails({ payment, close }: { payment: FinancePayment; close: () => void }) {
  return (
    <div
      className="fixed inset-0 z-[100] flex items-end justify-center bg-black/55 p-0 backdrop-blur-sm md:items-center md:p-6"
      onMouseDown={close}
    >
      <section
        role="dialog"
        aria-modal="true"
        aria-labelledby="payment-details-title"
        onMouseDown={(event) => event.stopPropagation()}
        className="max-h-[92vh] w-full max-w-4xl overflow-y-auto rounded-t-3xl bg-white shadow-2xl md:rounded-3xl"
      >
        <header className="sticky top-0 z-10 flex items-center justify-between gap-4 border-b border-border bg-white/95 px-6 py-5 backdrop-blur">
          <div>
            <div className="text-xs text-muted-foreground">To‘lov #{payment.id}</div>
            <h2
              id="payment-details-title"
              className="font-display text-2xl text-[color:var(--navy)]"
            >
              {money(payment.amount, payment.currency)}
            </h2>
          </div>
          <button
            type="button"
            onClick={close}
            aria-label="Yopish"
            className="rounded-xl border border-border p-2.5"
          >
            <X className="h-5 w-5" />
          </button>
        </header>
        <div className="space-y-6 p-6 md:p-8">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[
              ["Holat", payment.status_label],
              ["Provayder", payment.provider_label],
              ["Provayder tranzaksiya ID", payment.provider_transaction_id || "—"],
              ["Yaratilgan", dateTime(payment.created_at)],
              ["To‘langan", dateTime(payment.paid_at)],
              ["Bekor qilingan", dateTime(payment.cancelled_at)],
            ].map(([label, value]) => (
              <div key={label} className="rounded-2xl border border-border bg-[#fbfaf7] p-4">
                <div className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
                  {label}
                </div>
                <div className="mt-2 break-words text-sm font-medium">{value || "—"}</div>
              </div>
            ))}
          </div>
          <div className="grid gap-5 md:grid-cols-2">
            <div className="rounded-2xl border border-border p-5">
              <h3 className="font-display text-lg">Mijoz</h3>
              {payment.user ? (
                <dl className="mt-4 grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 text-sm">
                  <dt className="text-muted-foreground">Ism</dt>
                  <dd>{payment.user.display_name || "—"}</dd>
                  <dt className="text-muted-foreground">Ichki ID</dt>
                  <dd>#{payment.user.id}</dd>
                  <dt className="text-muted-foreground">Telegram ID</dt>
                  <dd>{payment.user.telegram_id}</dd>
                  <dt className="text-muted-foreground">Telegram</dt>
                  <dd>
                    {payment.user.username ? `@${payment.user.username}` : payment.user.telegram_id}
                  </dd>
                  <dt className="text-muted-foreground">Telefon</dt>
                  <dd>{payment.user.phone_number || "—"}</dd>
                  <dt className="text-muted-foreground">VIP</dt>
                  <dd>{payment.user.is_vip ? "Ha" : "Yo‘q"}</dd>
                </dl>
              ) : (
                <p className="mt-3 text-sm text-muted-foreground">Mijoz ma’lumoti yo‘q.</p>
              )}
            </div>
            <div className="rounded-2xl border border-border p-5">
              <h3 className="font-display text-lg">Ish</h3>
              {payment.case ? (
                <dl className="mt-4 grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 text-sm">
                  <dt className="text-muted-foreground">ID</dt>
                  <dd>#{payment.case.id}</dd>
                  <dt className="text-muted-foreground">Mavzu</dt>
                  <dd>{payment.case.topic_name || "—"}</dd>
                  <dt className="text-muted-foreground">Kategoriya</dt>
                  <dd>{payment.case.category_label}</dd>
                  <dt className="text-muted-foreground">Holat</dt>
                  <dd>{payment.case.status_label}</dd>
                  <dt className="text-muted-foreground">Guruh chat ID</dt>
                  <dd>{payment.case.group_chat_id || "—"}</dd>
                  <dt className="text-muted-foreground">Topic ID</dt>
                  <dd>{payment.case.message_thread_id || "—"}</dd>
                  <dt className="text-muted-foreground">Yaratilgan</dt>
                  <dd>{dateTime(payment.case.created_at)}</dd>
                  <dt className="text-muted-foreground">Yangilangan</dt>
                  <dd>{dateTime(payment.case.updated_at)}</dd>
                </dl>
              ) : (
                <p className="mt-3 text-sm text-muted-foreground">Ish biriktirilmagan.</p>
              )}
            </div>
          </div>
          <div>
            <h3 className="font-display text-xl">Provayder tranzaksiyalari</h3>
            <div className="mt-4 space-y-3">
              {payment.transactions.payme.map((transaction) => (
                <div
                  key={`payme-${transaction.id}`}
                  className="rounded-2xl border border-border p-5 text-sm"
                >
                  <div className="flex flex-wrap justify-between gap-2">
                    <strong>Payme · {transaction.transaction_id}</strong>
                    <span>state: {transaction.state}</span>
                  </div>
                  <div className="mt-2 text-muted-foreground">
                    {money(transaction.amount, payment.currency)} ·{" "}
                    {dateTime(transaction.created_at)}
                  </div>
                  <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-xs">
                    <dt className="text-muted-foreground">Sabab kodi</dt>
                    <dd>{transaction.reason ?? "—"}</dd>
                    <dt className="text-muted-foreground">Create time</dt>
                    <dd>{transaction.create_time ?? "—"}</dd>
                    <dt className="text-muted-foreground">Perform time</dt>
                    <dd>{transaction.perform_time ?? "—"}</dd>
                    <dt className="text-muted-foreground">Cancel time</dt>
                    <dd>{transaction.cancel_time ?? "—"}</dd>
                  </dl>
                  <JsonBlock label="Fiscal payload" value={transaction.fiscal_payload} />
                </div>
              ))}
              {payment.transactions.click.map((transaction) => (
                <div
                  key={`click-${transaction.id}`}
                  className="rounded-2xl border border-border p-5 text-sm"
                >
                  <div className="flex flex-wrap justify-between gap-2">
                    <strong>Click · {transaction.click_trans_id}</strong>
                    <span>state: {transaction.state}</span>
                  </div>
                  <div className="mt-2 text-muted-foreground">
                    {money(transaction.amount, payment.currency)} ·{" "}
                    {dateTime(transaction.created_at)}
                  </div>
                  <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-xs">
                    <dt className="text-muted-foreground">Click paydoc ID</dt>
                    <dd>{transaction.click_paydoc_id || "—"}</dd>
                    <dt className="text-muted-foreground">Prepare ID</dt>
                    <dd>{transaction.merchant_prepare_id ?? "—"}</dd>
                    <dt className="text-muted-foreground">Xato kodi</dt>
                    <dd>{transaction.error ?? "—"}</dd>
                    <dt className="text-muted-foreground">Sign time</dt>
                    <dd>{dateTime(transaction.sign_time)}</dd>
                    <dt className="text-muted-foreground">Yakunlangan</dt>
                    <dd>{dateTime(transaction.completed_at)}</dd>
                    <dt className="text-muted-foreground">Bekor qilingan</dt>
                    <dd>{dateTime(transaction.cancelled_at)}</dd>
                  </dl>
                  {transaction.error_note && (
                    <p className="mt-2 text-red-700">{transaction.error_note}</p>
                  )}
                  <JsonBlock label="Raw payload" value={transaction.raw_payload} />
                </div>
              ))}
              {!payment.transactions.payme.length && !payment.transactions.click.length && (
                <p className="text-sm text-muted-foreground">Provayder tranzaksiyasi topilmadi.</p>
              )}
            </div>
          </div>
          <JsonBlock label="To‘lov payload" value={payment.payload} />
        </div>
      </section>
    </div>
  );
}

function EntryForm({
  entry,
  close,
  saved,
}: {
  entry: FinanceEntry | null;
  close: () => void;
  saved: () => Promise<void>;
}) {
  const [form, setForm] = useState<FinanceEntryInput>(() =>
    entry
      ? {
          direction: entry.direction,
          kind: entry.kind === "adjustment" ? "adjustment" : "manual",
          amount: entry.amount,
          currency: entry.currency,
          description: entry.description,
          occurred_at: entry.occurred_at
            ? new Date(entry.occurred_at).toISOString().slice(0, 16)
            : "",
          details:
            typeof entry.details === "object" && entry.details
              ? (entry.details as Record<string, unknown>)
              : {},
        }
      : emptyEntry,
  );
  const [details, setDetails] = useState(() =>
    Object.keys(form.details ?? {}).length ? JSON.stringify(form.details, null, 2) : "",
  );
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      let parsed: Record<string, unknown> = {};
      if (details.trim()) {
        const value = JSON.parse(details) as unknown;
        if (!value || Array.isArray(value) || typeof value !== "object")
          throw new Error("Qo‘shimcha ma’lumot JSON object bo‘lishi kerak.");
        parsed = value as Record<string, unknown>;
      }
      const payload = {
        ...form,
        amount: String(form.amount).replace(/\s/g, ""),
        occurred_at: form.occurred_at ? new Date(form.occurred_at).toISOString() : undefined,
        details: parsed,
      };
      if (entry) await updateFinanceEntry(entry.id, payload);
      else await createFinanceEntry(payload);
      await saved();
      close();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Kirim-chiqimni saqlab bo‘lmadi.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      className="fixed inset-0 z-[100] flex items-end justify-center bg-black/55 backdrop-blur-sm md:items-center md:p-6"
      onMouseDown={close}
    >
      <form
        role="dialog"
        aria-modal="true"
        aria-labelledby="entry-form-title"
        onSubmit={submit}
        onMouseDown={(event) => event.stopPropagation()}
        className="max-h-[92vh] w-full max-w-2xl overflow-y-auto rounded-t-3xl bg-white p-6 shadow-2xl md:rounded-3xl md:p-8"
      >
        <div className="flex items-center justify-between gap-4">
          <div>
            <div className="text-xs text-muted-foreground">Qo‘lda kiritiladigan pul oqimi</div>
            <h2 id="entry-form-title" className="font-display text-2xl">
              {entry ? "Yozuvni tahrirlash" : "Yangi kirim yoki chiqim"}
            </h2>
          </div>
          <button
            type="button"
            onClick={close}
            aria-label="Yopish"
            className="rounded-xl border border-border p-2"
          >
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="mt-7 grid gap-5 sm:grid-cols-2">
          <label className="text-sm font-medium">
            Yo‘nalish
            <select
              value={form.direction}
              onChange={(e) =>
                setForm({ ...form, direction: e.target.value as "income" | "expense" })
              }
              className="mt-2 w-full rounded-xl border border-border bg-white px-4 py-3 outline-none focus:border-[color:var(--gold)]"
            >
              <option value="income">Kirim</option>
              <option value="expense">Chiqim</option>
            </select>
          </label>
          <label className="text-sm font-medium">
            Turi
            <select
              value={form.kind}
              onChange={(e) =>
                setForm({ ...form, kind: e.target.value as "manual" | "adjustment" })
              }
              className="mt-2 w-full rounded-xl border border-border bg-white px-4 py-3 outline-none focus:border-[color:var(--gold)]"
            >
              <option value="manual">Qo‘lda kiritilgan</option>
              <option value="adjustment">Tuzatish</option>
            </select>
          </label>
          <label className="text-sm font-medium">
            Summa
            <input
              required
              inputMode="decimal"
              value={form.amount}
              onChange={(e) => setForm({ ...form, amount: e.target.value })}
              placeholder="Masalan: 2500000"
              className="mt-2 w-full rounded-xl border border-border px-4 py-3 outline-none focus:border-[color:var(--gold)]"
            />
          </label>
          <label className="text-sm font-medium">
            Valyuta
            <input
              required
              maxLength={8}
              value={form.currency}
              onChange={(e) => setForm({ ...form, currency: e.target.value.toUpperCase() })}
              className="mt-2 w-full rounded-xl border border-border px-4 py-3 outline-none focus:border-[color:var(--gold)]"
            />
          </label>
          <label className="text-sm font-medium sm:col-span-2">
            Sana va vaqt
            <input
              type="datetime-local"
              value={form.occurred_at}
              onChange={(e) => setForm({ ...form, occurred_at: e.target.value })}
              className="mt-2 w-full rounded-xl border border-border px-4 py-3 outline-none focus:border-[color:var(--gold)]"
            />
          </label>
          <label className="text-sm font-medium sm:col-span-2">
            Izoh
            <textarea
              required
              rows={3}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              placeholder="Pul oqimi sababi va qisqa izoh"
              className="mt-2 w-full rounded-xl border border-border px-4 py-3 outline-none focus:border-[color:var(--gold)]"
            />
          </label>
          <label className="text-sm font-medium sm:col-span-2">
            Qo‘shimcha ma’lumot (JSON, ixtiyoriy)
            <textarea
              rows={4}
              value={details}
              onChange={(e) => setDetails(e.target.value)}
              placeholder={'{"hujjat": "INV-001"}'}
              className="mt-2 w-full rounded-xl border border-border px-4 py-3 font-mono text-xs outline-none focus:border-[color:var(--gold)]"
            />
          </label>
        </div>
        {error && (
          <p role="alert" className="mt-5 rounded-xl bg-red-50 p-3 text-sm text-red-700">
            {error}
          </p>
        )}
        <div className="mt-7 flex flex-wrap justify-end gap-3">
          <button
            type="button"
            onClick={close}
            className="rounded-xl border border-border px-5 py-3 text-sm font-medium"
          >
            Bekor qilish
          </button>
          <button
            disabled={busy}
            className="rounded-xl bg-[color:var(--navy)] px-6 py-3 text-sm font-semibold text-white disabled:opacity-50"
          >
            {busy ? "Saqlanmoqda..." : "Saqlash"}
          </button>
        </div>
      </form>
    </div>
  );
}

export function FinanceEditor() {
  const [data, setData] = useState<FinanceData | null>(null);
  const [query, setQuery] = useState<FinanceQuery>({
    payment_page: 1,
    entry_page: 1,
    page_size: 20,
  });
  const [draft, setDraft] = useState<FinanceQuery>({ page_size: 20 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [payment, setPayment] = useState<FinancePayment | null>(null);
  const [editing, setEditing] = useState<FinanceEntry | "new" | null>(null);
  const [openEntry, setOpenEntry] = useState<number | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setData(await getFinanceData(query));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Moliya ma’lumotlarini yuklab bo‘lmadi.");
    } finally {
      setLoading(false);
    }
  }, [query]);

  useEffect(() => {
    void load();
  }, [load]);

  function applyFilters(event: FormEvent) {
    event.preventDefault();
    setQuery({
      ...draft,
      payment_page: 1,
      entry_page: 1,
      page_size: Number(draft.page_size || 20),
    });
  }
  function clearFilters() {
    const next = { page_size: 20 };
    setDraft(next);
    setQuery({ ...next, payment_page: 1, entry_page: 1 });
  }
  async function remove(entry: FinanceEntry) {
    if (entry.is_automatic) return;
    if (!window.confirm(`“${entry.description}” yozuvini o‘chirishni tasdiqlaysizmi?`)) return;
    try {
      await deleteFinanceEntry(entry.id);
      await load();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Yozuv o‘chirilmadi.");
    }
  }

  const activeFilterCount = useMemo(
    () =>
      [
        query.status,
        query.provider,
        query.direction,
        query.kind,
        query.q,
        query.date_from,
        query.date_to,
      ].filter(Boolean).length,
    [query],
  );

  return (
    <section aria-labelledby="finance-title">
      <div className="flex flex-col justify-between gap-5 lg:flex-row lg:items-end">
        <div className="max-w-3xl">
          <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-[color:var(--gold-deep)]">
            <span className="h-px w-8 bg-[color:var(--gold)]" /> Moliya nazorati
          </div>
          <h1
            id="finance-title"
            className="font-display text-3xl text-[color:var(--navy)] md:text-4xl"
          >
            To‘lovlar va pul oqimi
          </h1>
          <p className="mt-3 text-sm leading-relaxed text-muted-foreground md:text-base">
            Click va Payme to‘lovlari, kirim-chiqimlar, provayder tranzaksiyalari hamda qo‘lda
            kiritilgan xarajatlarni bitta joyda nazorat qiling.
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            onClick={() => void load()}
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-xl border border-border bg-white px-4 py-3 text-sm font-medium shadow-sm disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} /> Yangilash
          </button>
          <button
            type="button"
            onClick={() => setEditing("new")}
            className="inline-flex items-center gap-2 rounded-xl bg-[color:var(--gold)] px-5 py-3 text-sm font-semibold text-[color:var(--navy)] shadow-sm"
          >
            <Plus className="h-4 w-4" /> Kirim/chiqim qo‘shish
          </button>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="mt-6 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700"
        >
          {error}
        </div>
      )}

      <div className="mt-8 grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {[
          {
            label: "Jami kirim",
            value: data ? money(data.summary.income, data.summary.currency) : "—",
            icon: ArrowUpCircle,
            color: "bg-emerald-50 text-emerald-700",
          },
          {
            label: "Jami chiqim",
            value: data ? money(data.summary.expense, data.summary.currency) : "—",
            icon: ArrowDownCircle,
            color: "bg-red-50 text-red-700",
          },
          {
            label: "Sof qoldiq",
            value: data ? money(data.summary.net, data.summary.currency) : "—",
            icon: Banknote,
            color: "bg-blue-50 text-blue-700",
          },
          {
            label: "To‘lovlar / yozuvlar",
            value: data ? `${data.summary.payments_count} / ${data.summary.entries_count}` : "—",
            icon: WalletCards,
            color: "bg-amber-50 text-amber-700",
          },
        ].map((card) => (
          <article
            key={card.label}
            className="rounded-3xl border border-white/80 bg-white p-6 shadow-[0_14px_45px_rgba(15,29,50,0.07)]"
          >
            <div className={`flex h-11 w-11 items-center justify-center rounded-2xl ${card.color}`}>
              <card.icon className="h-5 w-5" />
            </div>
            <div className="mt-5 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              {card.label}
            </div>
            <div className="mt-2 break-words font-display text-2xl text-[color:var(--navy)] md:text-3xl">
              {card.value}
            </div>
          </article>
        ))}
      </div>

      <form
        onSubmit={applyFilters}
        className="mt-7 rounded-3xl border border-border bg-white p-5 shadow-card md:p-6"
      >
        <div className="flex items-center justify-between gap-3">
          <h2 className="flex items-center gap-2 font-display text-xl">
            <Filter className="h-5 w-5 text-[color:var(--gold-deep)]" /> Filterlar
          </h2>
          {activeFilterCount > 0 && (
            <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-medium text-amber-800">
              {activeFilterCount} ta faol
            </span>
          )}
        </div>
        <div className="mt-5 grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          <label className="relative md:col-span-2">
            <span className="sr-only">Qidiruv</span>
            <Search className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <input
              value={draft.q ?? ""}
              onChange={(e) => setDraft({ ...draft, q: e.target.value })}
              placeholder="ID, mijoz, telefon, username yoki izoh..."
              className="w-full rounded-xl border border-border py-3 pl-11 pr-4 text-sm outline-none focus:border-[color:var(--gold)]"
            />
          </label>
          <select
            aria-label="To‘lov holati"
            value={draft.status ?? ""}
            onChange={(e) => setDraft({ ...draft, status: e.target.value })}
            className="rounded-xl border border-border bg-white px-4 py-3 text-sm outline-none"
          >
            <option value="">Barcha holatlar</option>
            {data?.filters.statuses.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
          <select
            aria-label="Provayder"
            value={draft.provider ?? ""}
            onChange={(e) => setDraft({ ...draft, provider: e.target.value })}
            className="rounded-xl border border-border bg-white px-4 py-3 text-sm outline-none"
          >
            <option value="">Barcha provayderlar</option>
            {data?.filters.providers.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
          <select
            aria-label="Pul yo‘nalishi"
            value={draft.direction ?? ""}
            onChange={(e) => setDraft({ ...draft, direction: e.target.value })}
            className="rounded-xl border border-border bg-white px-4 py-3 text-sm outline-none"
          >
            <option value="">Kirim va chiqim</option>
            {data?.filters.directions.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
          <select
            aria-label="Pul oqimi turi"
            value={draft.kind ?? ""}
            onChange={(e) => setDraft({ ...draft, kind: e.target.value })}
            className="rounded-xl border border-border bg-white px-4 py-3 text-sm outline-none"
          >
            <option value="">Barcha turlar</option>
            {data?.filters.kinds.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
          <label className="text-xs text-muted-foreground">
            Dan
            <input
              type="date"
              value={draft.date_from ?? ""}
              onChange={(e) => setDraft({ ...draft, date_from: e.target.value })}
              className="mt-1 block w-full rounded-xl border border-border px-4 py-2.5 text-sm text-foreground outline-none"
            />
          </label>
          <label className="text-xs text-muted-foreground">
            Gacha
            <input
              type="date"
              value={draft.date_to ?? ""}
              onChange={(e) => setDraft({ ...draft, date_to: e.target.value })}
              className="mt-1 block w-full rounded-xl border border-border px-4 py-2.5 text-sm text-foreground outline-none"
            />
          </label>
        </div>
        <div className="mt-5 flex flex-wrap justify-end gap-3">
          <button
            type="button"
            onClick={clearFilters}
            className="rounded-xl border border-border px-5 py-2.5 text-sm font-medium"
          >
            Tozalash
          </button>
          <button className="rounded-xl bg-[color:var(--navy)] px-6 py-2.5 text-sm font-semibold text-white">
            Qo‘llash
          </button>
        </div>
      </form>

      {data && (
        <div className="mt-7 grid gap-5 xl:grid-cols-2">
          {[
            {
              title: "To‘lov holatlari",
              icon: CircleDollarSign,
              values: data.breakdowns.payment_status,
            },
            { title: "Provayderlar", icon: ReceiptText, values: data.breakdowns.payment_provider },
            {
              title: "Kirim va chiqim",
              icon: Banknote,
              values: data.breakdowns.cashflow_direction,
            },
            {
              title: "Pul oqimi turlari",
              icon: WalletCards,
              values: data.breakdowns.cashflow_kind,
            },
          ].map((group) => (
            <article
              key={group.title}
              className="rounded-3xl border border-border bg-white p-6 shadow-card"
            >
              <h2 className="flex items-center gap-2 font-display text-xl">
                <group.icon className="h-5 w-5 text-[color:var(--gold-deep)]" /> {group.title}
              </h2>
              <div className="mt-5 grid gap-3 sm:grid-cols-2">
                {group.values.map((value) => (
                  <div key={value.value} className="rounded-2xl bg-[#fbfaf7] p-4">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-sm font-medium">{value.label}</span>
                      <span className={`rounded-full px-2 py-0.5 text-xs ${badge(value.value)}`}>
                        {value.count}
                      </span>
                    </div>
                    <div className="mt-2 font-display text-lg">
                      {money(value.total, data.summary.currency)}
                    </div>
                  </div>
                ))}
              </div>
            </article>
          ))}
        </div>
      )}

      <article className="mt-7 overflow-hidden rounded-3xl border border-border bg-white shadow-card">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-border px-5 py-5 md:px-7">
          <div>
            <h2 className="font-display text-2xl text-[color:var(--navy)]">Barcha to‘lovlar</h2>
            <p className="mt-1 text-xs text-muted-foreground">
              Click/Payme to‘lovlari va provayder tranzaksiyalari
            </p>
          </div>
          {loading && <RefreshCw className="h-5 w-5 animate-spin text-[color:var(--gold-deep)]" />}
        </header>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[900px] text-left text-sm">
            <thead className="bg-[#fbfaf7] text-[10px] uppercase tracking-wider text-muted-foreground">
              <tr>
                <th className="px-6 py-4">ID / sana</th>
                <th className="px-6 py-4">Mijoz</th>
                <th className="px-6 py-4">Provayder</th>
                <th className="px-6 py-4">Summa</th>
                <th className="px-6 py-4">Holat</th>
                <th className="px-6 py-4 text-right">Batafsil</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {data?.payments.items.map((item) => (
                <tr key={item.id} className="hover:bg-[#fbfaf7]">
                  <td className="px-6 py-4">
                    <div className="font-medium">#{item.id}</div>
                    <div className="mt-1 text-xs text-muted-foreground">
                      {dateTime(item.created_at)}
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <div className="font-medium">{item.user?.display_name || "Noma’lum mijoz"}</div>
                    <div className="mt-1 text-xs text-muted-foreground">
                      {item.user?.username
                        ? `@${item.user.username}`
                        : item.user?.telegram_id || "—"}
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <div>{item.provider_label}</div>
                    <div
                      className="mt-1 max-w-40 truncate text-xs text-muted-foreground"
                      title={item.provider_transaction_id}
                    >
                      {item.provider_transaction_id || "—"}
                    </div>
                  </td>
                  <td className="px-6 py-4 font-display text-base">
                    {money(item.amount, item.currency)}
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-medium ${badge(item.status)}`}
                    >
                      {item.status_label}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right">
                    <button
                      type="button"
                      onClick={() => setPayment(item)}
                      className="inline-flex items-center gap-1 rounded-lg border border-border px-3 py-2 text-xs font-medium hover:border-[color:var(--gold)]"
                    >
                      Ko‘rish <ChevronRight className="h-3.5 w-3.5" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!loading && !data?.payments.items.length && (
            <div className="p-12 text-center text-sm text-muted-foreground">
              To‘lovlar topilmadi.
            </div>
          )}
        </div>
        {data && (
          <Pagination
            data={data.payments.pagination}
            onPage={(page) => setQuery((current) => ({ ...current, payment_page: page }))}
          />
        )}
      </article>

      <article className="mt-7 overflow-hidden rounded-3xl border border-border bg-white shadow-card">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-border px-5 py-5 md:px-7">
          <div>
            <h2 className="font-display text-2xl text-[color:var(--navy)]">Kirim va chiqimlar</h2>
            <p className="mt-1 text-xs text-muted-foreground">
              Avtomatik to‘lov yozuvlari va qo‘lda kiritilgan operatsiyalar
            </p>
          </div>
          <button
            type="button"
            onClick={() => setEditing("new")}
            className="inline-flex items-center gap-2 rounded-xl border border-border px-4 py-2.5 text-sm font-medium hover:border-[color:var(--gold)]"
          >
            <Plus className="h-4 w-4" /> Yangi yozuv
          </button>
        </header>
        <div className="divide-y divide-border">
          {data?.entries.items.map((entry) => {
            const expanded = openEntry === entry.id;
            return (
              <div key={entry.id}>
                <button
                  type="button"
                  onClick={() => setOpenEntry(expanded ? null : entry.id)}
                  aria-expanded={expanded}
                  className="grid w-full gap-3 px-5 py-5 text-left transition hover:bg-[#fbfaf7] md:grid-cols-[48px_minmax(0,1fr)_auto_auto] md:items-center md:px-7"
                >
                  <span
                    className={`flex h-11 w-11 items-center justify-center rounded-2xl ${entry.direction === "income" ? "bg-emerald-50 text-emerald-700" : "bg-red-50 text-red-700"}`}
                  >
                    {entry.direction === "income" ? (
                      <ArrowUpCircle className="h-5 w-5" />
                    ) : (
                      <ArrowDownCircle className="h-5 w-5" />
                    )}
                  </span>
                  <span>
                    <span className="block font-medium text-[color:var(--navy)]">
                      {entry.description}
                    </span>
                    <span className="mt-1 block text-xs text-muted-foreground">
                      #{entry.id} · {entry.kind_label} · {dateTime(entry.occurred_at)}
                    </span>
                  </span>
                  <span
                    className={`font-display text-lg ${entry.direction === "income" ? "text-emerald-700" : "text-red-700"}`}
                  >
                    {entry.direction === "income" ? "+" : "−"}
                    {money(entry.amount, entry.currency)}
                  </span>
                  <ChevronDown
                    className={`hidden h-4 w-4 text-muted-foreground transition md:block ${expanded ? "rotate-180" : ""}`}
                  />
                </button>
                {expanded && (
                  <div className="border-t border-border bg-[#fbfaf7] px-5 py-5 md:px-7">
                    <div className="grid gap-4 text-sm sm:grid-cols-2 lg:grid-cols-4">
                      <div>
                        <div className="text-xs text-muted-foreground">Yo‘nalish</div>
                        <div className="mt-1 font-medium">{entry.direction_label}</div>
                      </div>
                      <div>
                        <div className="text-xs text-muted-foreground">Manba</div>
                        <div className="mt-1 font-medium">
                          {entry.is_automatic
                            ? `Avtomatik${entry.payment_id ? ` · to‘lov #${entry.payment_id}` : ""}`
                            : "Qo‘lda"}
                        </div>
                      </div>
                      <div>
                        <div className="text-xs text-muted-foreground">Yaratgan</div>
                        <div className="mt-1 font-medium">
                          {entry.created_by?.username || "Tizim"}
                        </div>
                      </div>
                      <div>
                        <div className="text-xs text-muted-foreground">Yangilangan</div>
                        <div className="mt-1 font-medium">{dateTime(entry.updated_at)}</div>
                      </div>
                    </div>
                    <div className="mt-4">
                      <JsonBlock label="Qo‘shimcha ma’lumot" value={entry.details} />
                    </div>
                    {!entry.is_automatic && (
                      <div className="mt-5 flex flex-wrap gap-3">
                        <button
                          type="button"
                          onClick={() => setEditing(entry)}
                          className="inline-flex items-center gap-2 rounded-lg border border-border bg-white px-4 py-2 text-xs font-medium"
                        >
                          <Edit3 className="h-3.5 w-3.5" /> Tahrirlash
                        </button>
                        <button
                          type="button"
                          onClick={() => void remove(entry)}
                          className="inline-flex items-center gap-2 rounded-lg border border-red-200 bg-white px-4 py-2 text-xs font-medium text-red-700"
                        >
                          <Trash2 className="h-3.5 w-3.5" /> O‘chirish
                        </button>
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
          {!loading && !data?.entries.items.length && (
            <div className="p-12 text-center text-sm text-muted-foreground">
              Kirim-chiqim yozuvlari topilmadi.
            </div>
          )}
        </div>
        {data && (
          <Pagination
            data={data.entries.pagination}
            onPage={(page) => setQuery((current) => ({ ...current, entry_page: page }))}
          />
        )}
      </article>

      {payment && <PaymentDetails payment={payment} close={() => setPayment(null)} />}
      {editing && (
        <EntryForm
          entry={editing === "new" ? null : editing}
          close={() => setEditing(null)}
          saved={load}
        />
      )}
    </section>
  );
}
