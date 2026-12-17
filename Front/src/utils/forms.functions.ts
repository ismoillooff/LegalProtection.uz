import { createServerFn } from "@tanstack/react-start";
import { z } from "zod";

async function sendLead(payload: Record<string, string>) {
  const endpoint = process.env.CMS_LEADS_API_URL ?? "http://127.0.0.1:8004/api/cms/leads/";
  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload),
    });
    const result = (await response.json().catch(() => ({}))) as {
      ok?: boolean;
      detail?: string;
    };
    if (!response.ok || !result.ok) {
      return { ok: false as const, error: result.detail || "Xabar yuborilmadi." };
    }
    return { ok: true as const };
  } catch (error) {
    console.error("Lead API error", error);
    return { ok: false as const, error: "Server bilan aloqa o‘rnatilmadi." };
  }
}

const contactSchema = z.object({
  name: z.string().trim().min(2, "Ism kamida 2 ta belgi").max(100),
  phone: z.string().trim().min(7, "Telefon kamida 7 ta belgi").max(30),
  email: z.string().trim().email("Email noto'g'ri").max(255).optional().or(z.literal("")),
  topic: z.string().trim().max(150).optional().or(z.literal("")),
  message: z.string().trim().min(5, "Xabar kamida 5 ta belgi").max(2000),
});

export const submitContact = createServerFn({ method: "POST" })
  .validator((input: unknown) => contactSchema.parse(input))
  .handler(async ({ data }) => {
    return sendLead({
      kind: "contact",
      name: data.name,
      phone: data.phone,
      email: data.email ?? "",
      topic: data.topic ?? "",
      message: data.message,
    });
  });

const bookingSchema = z.object({
  name: z.string().trim().min(2).max(100),
  phone: z.string().trim().min(7).max(30),
  email: z.string().trim().email().max(255).optional().or(z.literal("")),
  service: z.string().trim().min(1).max(150),
  preferred_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Sana noto'g'ri"),
  preferred_time: z.string().trim().min(1).max(20),
  notes: z.string().trim().max(1000).optional().or(z.literal("")),
});

export const submitBooking = createServerFn({ method: "POST" })
  .validator((input: unknown) => bookingSchema.parse(input))
  .handler(async ({ data }) => {
    return sendLead({
      kind: "booking",
      name: data.name,
      phone: data.phone,
      email: data.email ?? "",
      service: data.service,
      preferred_date: data.preferred_date,
      preferred_time: data.preferred_time,
      notes: data.notes ?? "",
    });
  });
