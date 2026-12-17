import { Outlet, Link, createRootRoute, HeadContent, Scripts } from "@tanstack/react-router";

import appCss from "../styles.css?url";
import { CmsProvider, useText } from "@/lib/cms";
import { getCmsContent } from "@/utils/cms.functions";
import { textFromRouteMatches } from "@/lib/texts";

function NotFoundComponent() {
  const text = useText();
  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-4">
      <div className="max-w-md text-center">
        <h1 className="text-7xl font-bold text-foreground">{text("global.not_found.code")}</h1>
        <h2 className="mt-4 text-xl font-semibold text-foreground">
          {text("global.not_found.title")}
        </h2>
        <p className="mt-2 text-sm text-muted-foreground">{text("global.not_found.description")}</p>
        <div className="mt-6">
          <Link
            to="/"
            className="inline-flex items-center justify-center rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground transition-colors hover:bg-primary/90"
          >
            {text("global.not_found.home")}
          </Link>
        </div>
      </div>
    </div>
  );
}

export const Route = createRootRoute({
  loader: () => getCmsContent(),
  head: ({ matches }) => ({
    meta: [
      { charSet: "utf-8" },
      { name: "viewport", content: "width=device-width, initial-scale=1" },
      { title: textFromRouteMatches(matches, "global.seo.title") },
      {
        name: "description",
        content: textFromRouteMatches(matches, "global.seo.description"),
      },
      { name: "author", content: textFromRouteMatches(matches, "global.seo.author") },
      { property: "og:title", content: textFromRouteMatches(matches, "global.seo.title") },
      {
        property: "og:description",
        content: textFromRouteMatches(matches, "global.seo.social_description"),
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
      { name: "twitter:title", content: textFromRouteMatches(matches, "global.seo.title") },
      {
        name: "twitter:description",
        content: textFromRouteMatches(matches, "global.seo.social_description"),
      },
      {
        property: "og:image",
        content: "https://legalprotection.uz/icon-512.png",
      },
      {
        name: "twitter:image",
        content: "https://legalprotection.uz/icon-512.png",
      },
    ],
    links: [
      { rel: "icon", type: "image/png", sizes: "32x32", href: "/favicon-32.png" },
      { rel: "icon", type: "image/png", sizes: "192x192", href: "/icon-192.png" },
      { rel: "apple-touch-icon", sizes: "180x180", href: "/apple-touch-icon.png" },
      { rel: "manifest", href: "/site.webmanifest" },
      { rel: "preconnect", href: "https://fonts.googleapis.com" },
      { rel: "preconnect", href: "https://fonts.gstatic.com", crossOrigin: "anonymous" },
      {
        rel: "stylesheet",
        href: "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap",
      },
      { rel: "stylesheet", href: appCss },
    ],
  }),
  shellComponent: RootShell,
  component: RootComponent,
  notFoundComponent: NotFoundComponent,
});

function RootShell({ children }: { children: React.ReactNode }) {
  return (
    <html lang="uz">
      <head>
        <HeadContent />
      </head>
      <body>
        {children}
        <Scripts />
      </body>
    </html>
  );
}

function RootComponent() {
  const content = Route.useLoaderData();
  return (
    <CmsProvider value={content}>
      <Outlet />
    </CmsProvider>
  );
}
