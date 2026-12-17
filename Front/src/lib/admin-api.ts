import type { CmsContent, CmsSettings } from "@/lib/cms";

export type AdminSession = {
  authenticated: boolean;
  username: string;
  csrf_token: string;
};

export type AdminResource =
  | "cases"
  | "services"
  | "pricing"
  | "consultations"
  | "videos"
  | "social_links";

export type FinanceOption = { value: string; label: string };
export type FinanceBreakdown = FinanceOption & { count: number; total: string };
export type FinancePagination = {
  page: number;
  page_size: number;
  total: number;
  pages: number;
  has_next: boolean;
  has_previous: boolean;
};

export type FinanceUser = {
  id: number;
  telegram_id: number | string;
  username: string | null;
  first_name: string;
  last_name: string;
  display_name: string;
  phone_number: string | null;
  is_vip: boolean;
};

export type FinanceCase = {
  id: number;
  status: string;
  status_label: string;
  category: string;
  category_label: string;
  topic_name: string;
  group_chat_id: number | string | null;
  message_thread_id: number | null;
  created_at: string;
  updated_at: string;
};

export type PaymeTransaction = {
  id: number;
  transaction_id: string;
  amount: string;
  state: number;
  reason: number | null;
  create_time: number | string | null;
  perform_time: number | string | null;
  cancel_time: number | string | null;
  fiscal_payload: unknown;
  created_at: string;
};

export type ClickTransaction = {
  id: number;
  click_trans_id: string;
  click_paydoc_id: string;
  merchant_prepare_id: string | number | null;
  amount: string;
  state: string | number;
  error: number | null;
  error_note: string;
  sign_time: string | null;
  raw_payload: unknown;
  created_at: string;
  completed_at: string | null;
  cancelled_at: string | null;
};

export type FinancePayment = {
  id: number;
  amount: string;
  currency: string;
  status: string;
  status_label: string;
  provider: string;
  provider_label: string;
  provider_transaction_id: string;
  payload: unknown;
  created_at: string;
  paid_at: string | null;
  cancelled_at: string | null;
  case: FinanceCase | null;
  user: FinanceUser | null;
  transactions: { payme: PaymeTransaction[]; click: ClickTransaction[] };
};

export type FinanceEntry = {
  id: number;
  direction: "income" | "expense";
  direction_label: string;
  kind: string;
  kind_label: string;
  is_automatic: boolean;
  payment_id: number | null;
  amount: string;
  currency: string;
  description: string;
  occurred_at: string;
  details: unknown;
  created_at: string;
  updated_at: string;
  created_by: { id: number; username: string } | null;
};

export type FinanceData = {
  summary: {
    income: string;
    expense: string;
    net: string;
    currency: string;
    payments_count: number;
    entries_count: number;
  };
  breakdowns: {
    payment_status: FinanceBreakdown[];
    payment_provider: FinanceBreakdown[];
    cashflow_direction: FinanceBreakdown[];
    cashflow_kind: FinanceBreakdown[];
  };
  payments: { items: FinancePayment[]; pagination: FinancePagination };
  entries: { items: FinanceEntry[]; pagination: FinancePagination };
  filters: {
    statuses: FinanceOption[];
    providers: FinanceOption[];
    directions: FinanceOption[];
    kinds: FinanceOption[];
  };
};

export type FinanceQuery = {
  payment_page?: number;
  entry_page?: number;
  page_size?: number;
  status?: string;
  provider?: string;
  direction?: string;
  kind?: string;
  q?: string;
  date_from?: string;
  date_to?: string;
};

export type FinanceEntryInput = {
  direction: "income" | "expense";
  kind?: "manual" | "adjustment";
  amount: string | number;
  currency?: string;
  description: string;
  occurred_at?: string;
  details?: Record<string, unknown>;
};

async function parseResponse<T>(response: Response): Promise<T> {
  const payload = (await response.json().catch(() => ({}))) as T & {
    detail?: string | string[];
  };
  if (!response.ok) {
    const details = Object.entries(payload as Record<string, unknown>)
      .map(([field, value]) => {
        const message = Array.isArray(value) ? value.join(" ") : String(value);
        return field === "detail" ? message : `${field}: ${message}`;
      })
      .join(" · ");
    throw new Error(details || "So‘rov bajarilmadi.");
  }
  return payload;
}

export async function getAdminSession(): Promise<AdminSession> {
  return parseResponse<AdminSession>(
    await fetch("/api/cms/session/", { credentials: "include", cache: "no-store" }),
  );
}

async function mutate<T>(url: string, method: string, body?: unknown): Promise<T> {
  const session = await getAdminSession();
  return parseResponse<T>(
    await fetch(url, {
      method,
      credentials: "include",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": session.csrf_token,
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    }),
  );
}

export function loginAdmin(username: string, password: string) {
  return mutate<AdminSession>("/api/cms/login/", "POST", { username, password });
}

export function logoutAdmin() {
  return mutate<{ authenticated: boolean }>("/api/cms/logout/", "POST");
}

export async function getAdminData(): Promise<CmsContent> {
  return parseResponse<CmsContent>(
    await fetch("/api/cms/admin/data/", { credentials: "include", cache: "no-store" }),
  );
}

export function saveSettings(settings: Partial<CmsSettings>) {
  return mutate<CmsSettings>("/api/cms/admin/settings/", "PATCH", settings);
}

export function saveTexts(texts: Record<string, string>) {
  return mutate<{ texts: Record<string, string> }>("/api/cms/admin/texts/", "PATCH", { texts });
}

export async function getFinanceData(query: FinanceQuery = {}): Promise<FinanceData> {
  const params = new URLSearchParams();
  Object.entries(query).forEach(([key, value]) => {
    if (value !== undefined && value !== "") params.set(key, String(value));
  });
  const suffix = params.size ? `?${params.toString()}` : "";
  return parseResponse<FinanceData>(
    await fetch(`/api/cms/admin/finance/${suffix}`, { credentials: "include", cache: "no-store" }),
  );
}

export function createFinanceEntry(data: FinanceEntryInput) {
  return mutate<FinanceEntry>("/api/cms/admin/finance/entries/", "POST", data);
}

export function updateFinanceEntry(id: number, data: Partial<FinanceEntryInput>) {
  return mutate<FinanceEntry>(`/api/cms/admin/finance/entries/${id}/`, "PATCH", data);
}

export function deleteFinanceEntry(id: number) {
  return mutate<{ deleted: boolean; id: number }>(
    `/api/cms/admin/finance/entries/${id}/`,
    "DELETE",
  );
}

export function createResource(resource: AdminResource, data: Record<string, unknown>) {
  return mutate<Record<string, unknown>>(`/api/cms/admin/${resource}/`, "POST", data);
}

export function updateResource(resource: AdminResource, pk: number, data: Record<string, unknown>) {
  return mutate<Record<string, unknown>>(`/api/cms/admin/${resource}/${pk}/`, "PATCH", data);
}

export function deleteResource(resource: AdminResource, pk: number) {
  return mutate<{ deleted: boolean }>(`/api/cms/admin/${resource}/${pk}/`, "DELETE");
}
