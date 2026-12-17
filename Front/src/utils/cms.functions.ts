import { createServerFn } from "@tanstack/react-start";
import type { CmsContent } from "@/lib/cms";

export const getCmsContent = createServerFn({ method: "GET" }).handler(async () => {
  const endpoint = process.env.CMS_API_URL ?? "http://127.0.0.1:8004/api/cms/public/";
  try {
    const response = await fetch(endpoint, {
      headers: { Accept: "application/json" },
      cache: "no-store",
    });
    if (!response.ok) throw new Error(`CMS API ${response.status}`);
    return (await response.json()) as CmsContent;
  } catch (error) {
    console.error("CMS content could not be loaded; static fallback is used.", error);
    return null;
  }
});
