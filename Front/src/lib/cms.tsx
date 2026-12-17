import { createContext, useCallback, useContext, type ReactNode } from "react";
import {
  cases as staticCases,
  consultationTypes as staticConsultations,
  pricing as staticPricing,
  services as staticServices,
  videos as staticVideos,
} from "@/data/site";
import { resolveText } from "@/lib/texts";

export type CmsSettings = {
  site_name: string;
  tagline: string;
  phone: string;
  email: string;
  address: string;
  working_hours: string;
  telegram_bot: string;
  telegram_channel_id?: string;
  telegram_url: string;
  instagram_url: string;
  youtube_url: string;
  updated_at?: string | null;
};

export type CmsSocialLink = {
  pk: number;
  platform: string;
  platform_label?: string;
  url: string;
  sort_order: number;
  is_active: boolean;
};

export type CmsCase = {
  pk: number;
  id: number | string;
  title: string;
  category: string;
  problem: string;
  solution: string;
  result: string;
  date: string;
  duration: string;
  sort_order: number;
  is_active: boolean;
};

export type CmsService = {
  pk: number;
  slug: string;
  icon: string;
  name: string;
  short: string;
  details: string[];
  sort_order: number;
  is_active: boolean;
};

export type CmsPricing = {
  pk: number;
  name: string;
  price: string;
  suffix: string;
  description: string;
  features: string[];
  highlight: boolean;
  sort_order: number;
  is_active: boolean;
};

export type CmsConsultation = {
  pk: number;
  title: string;
  desc: string;
  price: string;
  sort_order: number;
  is_active: boolean;
};

export type CmsVideo = {
  pk: number;
  id: string;
  youtube_id: string;
  youtube_url: string;
  title: string;
  category: string;
  duration: string;
  description: string;
  featured: boolean;
  sort_order: number;
  is_active: boolean;
};

export type CmsContent = {
  settings: CmsSettings;
  texts: Record<string, string>;
  social_links: CmsSocialLink[];
  cases: CmsCase[];
  services: CmsService[];
  pricing: CmsPricing[];
  consultations: CmsConsultation[];
  videos: CmsVideo[];
};

const iconNames = ["Gavel", "Building2", "Users", "Briefcase", "Home", "FileSignature"];

export const fallbackCms: CmsContent = {
  settings: {
    site_name: "Advokatura",
    tagline: "Universal Legal Protection",
    phone: "+998 71 200 00 00",
    email: "info@advokatura.uz",
    address: "Toshkent sh., Amir Temur ko‘chasi 12",
    working_hours: "Du-Ju 9:00 — 18:00",
    telegram_bot: "@advokatura_bot",
    telegram_channel_id: "",
    telegram_url: "",
    instagram_url: "",
    youtube_url: "https://youtube.com",
  },
  texts: {},
  social_links: [],
  services: staticServices.map((item, index) => ({
    ...item,
    pk: index + 1,
    icon: iconNames[index] ?? "Scale",
    sort_order: index,
    is_active: true,
  })),
  cases: staticCases.map((item, index) => ({
    ...item,
    pk: index + 1,
    sort_order: index,
    is_active: true,
  })),
  pricing: staticPricing.map((item, index) => ({
    ...item,
    pk: index + 1,
    sort_order: index,
    is_active: true,
  })),
  consultations: staticConsultations.map((item, index) => ({
    ...item,
    pk: index + 1,
    sort_order: index,
    is_active: true,
  })),
  videos: staticVideos.map((item, index) => ({
    ...item,
    pk: index + 1,
    youtube_id: item.id,
    youtube_url: `https://www.youtube.com/watch?v=${item.id}`,
    featured: index === 0,
    sort_order: index,
    is_active: true,
  })),
};

const CmsContext = createContext<CmsContent>(fallbackCms);

export function CmsProvider({
  value,
  children,
}: {
  value: CmsContent | null;
  children: ReactNode;
}) {
  const normalized = value
    ? { ...value, texts: value.texts ?? {}, social_links: value.social_links ?? [] }
    : fallbackCms;
  return <CmsContext.Provider value={normalized}>{children}</CmsContext.Provider>;
}

export function useCms() {
  return useContext(CmsContext);
}

/** Returns an editor-backed public text with a catalog/fallback default. */
export function useText() {
  const { texts } = useCms();
  return useCallback(
    (key: string, fallback?: string) => resolveText(texts, key, fallback),
    [texts],
  );
}
