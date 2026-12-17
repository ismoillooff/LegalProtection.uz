import { Link } from "@tanstack/react-router";
import { Mail, Phone, MapPin, Send } from "lucide-react";
import { useCms, useText } from "@/lib/cms";
import { SocialIcon, hasSocialIcon } from "@/components/site/SocialIcon";

export function Footer() {
  const { settings, social_links } = useCms();
  const text = useText();
  const ariaKeys: Record<string, string> = {
    telegram: "global.footer.telegram_aria",
    instagram: "global.footer.instagram_aria",
    youtube: "global.footer.youtube_aria",
    facebook: "global.footer.facebook_aria",
  };
  const socialLinks = (social_links ?? []).filter(
    (link) => link.is_active && link.url && hasSocialIcon(link.platform),
  );
  return (
    <footer className="relative bg-[color:var(--navy-deep)] text-white/80">
      <div className="absolute inset-x-0 top-0 h-px shimmer-gold" />
      <div className="container-px mx-auto max-w-7xl py-20">
        <div className="grid gap-12 md:grid-cols-2 lg:grid-cols-4">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center">
                <img
                  src="/icon-192.png"
                  alt={`${settings.site_name} ${text("global.logo_alt_suffix")}`}
                  width={48}
                  height={48}
                  loading="lazy"
                  className="h-12 w-12 object-contain"
                />
              </div>
              <div className="leading-tight">
                <div className="font-display text-xl text-white">{settings.site_name}</div>
                <div className="text-[10px] uppercase tracking-[0.25em] text-[color:var(--gold)]">
                  {settings.tagline}
                </div>
              </div>
            </div>
            <p className="mt-5 max-w-xs text-sm leading-relaxed text-white/60">
              {text("global.footer.description")}
            </p>
          </div>

          <div>
            <h4 className="font-display text-lg text-white">{text("global.footer.site")}</h4>
            <div className="gold-divider mt-3" />
            <ul className="mt-5 space-y-3 text-sm">
              <li>
                <Link to="/about" className="hover:text-[color:var(--gold)] transition-colors">
                  {text("global.nav.about")}
                </Link>
              </li>
              <li>
                <Link to="/services" className="hover:text-[color:var(--gold)] transition-colors">
                  {text("global.nav.services")}
                </Link>
              </li>
              <li>
                <Link to="/cases" className="hover:text-[color:var(--gold)] transition-colors">
                  {text("global.footer.cases_blog")}
                </Link>
              </li>
              <li>
                <Link to="/videos" className="hover:text-[color:var(--gold)] transition-colors">
                  {text("global.footer.video_advice")}
                </Link>
              </li>
              <li>
                <Link to="/booking" className="hover:text-[color:var(--gold)] transition-colors">
                  {text("global.nav.booking")}
                </Link>
              </li>
              <li>
                <Link to="/contact" className="hover:text-[color:var(--gold)] transition-colors">
                  {text("global.footer.contact_faq")}
                </Link>
              </li>
              <li>
                <Link to="/privacy" className="hover:text-[color:var(--gold)] transition-colors">
                  {text("global.footer.privacy")}
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h4 className="font-display text-lg text-white">{text("global.footer.contact")}</h4>
            <div className="gold-divider mt-3" />
            <ul className="mt-5 space-y-3 text-sm">
              <li className="flex items-start gap-3">
                <Phone className="mt-0.5 h-4 w-4 shrink-0 text-[color:var(--gold)]" />
                <a href={`tel:${settings.phone.replace(/\s/g, "")}`}>{settings.phone}</a>
              </li>
              <li className="flex items-start gap-3">
                <Mail className="mt-0.5 h-4 w-4 shrink-0 text-[color:var(--gold)]" />
                <a href={`mailto:${settings.email}`}>{settings.email}</a>
              </li>
              <li className="flex items-start gap-3">
                <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-[color:var(--gold)]" />
                <span>{settings.address}</span>
              </li>
            </ul>
          </div>

          <div>
            <h4 className="font-display text-lg text-white">{text("global.footer.news")}</h4>
            <div className="gold-divider mt-3" />
            <p className="mt-5 text-sm text-white/60">{text("global.footer.news_description")}</p>
            <form
              onSubmit={(e) => e.preventDefault()}
              className="mt-4 flex items-center gap-2 rounded-full border border-white/10 bg-white/5 p-1.5"
            >
              <input
                type="email"
                placeholder={text("global.footer.email_placeholder")}
                className="flex-1 bg-transparent px-3 py-1.5 text-sm text-white outline-none placeholder:text-white/40"
              />
              <button
                type="submit"
                aria-label={text("global.footer.subscribe_aria")}
                className="inline-flex h-9 w-9 items-center justify-center rounded-full bg-[color:var(--gold)] text-[color:var(--navy)] transition-transform hover:scale-105"
              >
                <Send className="h-4 w-4" />
              </button>
            </form>
            {socialLinks.length > 0 && (
              <div className="mt-5 flex flex-wrap gap-3">
                {socialLinks.map((link) => (
                  <a
                    key={link.pk}
                    href={link.url}
                    target="_blank"
                    rel="noreferrer"
                    aria-label={
                      ariaKeys[link.platform]
                        ? text(ariaKeys[link.platform])
                        : (link.platform_label ?? link.platform)
                    }
                    className="inline-flex h-9 w-9 items-center justify-center rounded-full border border-white/10 transition-colors hover:border-[color:var(--gold)] hover:text-[color:var(--gold)]"
                  >
                    <SocialIcon platform={link.platform} className="h-4 w-4" />
                  </a>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="mt-16 flex flex-col items-center justify-between gap-4 border-t border-white/10 pt-8 md:flex-row">
          <p className="text-xs text-white/50">
            © {new Date().getFullYear()} {settings.site_name}. {text("global.footer.rights")}
          </p>
          <p className="text-xs text-white/40">{text("global.footer.credit")}</p>
        </div>
      </div>
    </footer>
  );
}
