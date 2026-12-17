import { Link, useLocation } from "@tanstack/react-router";
import { motion, AnimatePresence } from "framer-motion";
import { useEffect, useState } from "react";
import { Menu, X } from "lucide-react";
import { useCms, useText } from "@/lib/cms";

export function Navbar() {
  const { settings } = useCms();
  const text = useText();
  const links = [
    { to: "/", label: text("global.nav.home") },
    { to: "/about", label: text("global.nav.about") },
    { to: "/services", label: text("global.nav.services") },
    { to: "/cases", label: text("global.nav.cases") },
    { to: "/videos", label: text("global.nav.videos") },
    { to: "/contact", label: text("global.nav.contact") },
  ] as const;
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const location = useLocation();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    setOpen(false);
  }, [location.pathname]);

  return (
    <motion.header
      initial={{ y: -80, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
      className={`fixed inset-x-0 top-0 z-50 transition-all duration-500 ${
        scrolled ? "bg-[color:var(--navy)]/95 backdrop-blur-xl shadow-elegant" : "bg-transparent"
      }`}
    >
      <div className="container-px mx-auto flex h-20 max-w-7xl items-center justify-between gap-4">
        <Link to="/" className="group flex items-center gap-3 shrink-0">
          <motion.div
            whileHover={{ rotate: 6, scale: 1.06 }}
            transition={{ type: "spring", stiffness: 300 }}
            className="flex h-12 w-12 items-center justify-center"
          >
            <img
              src="/icon-192.png"
              alt={`${settings.site_name} ${text("global.logo_alt_suffix")}`}
              width={48}
              height={48}
              className="h-12 w-12 object-contain drop-shadow-[0_3px_8px_rgba(218,165,32,0.3)]"
            />
          </motion.div>
          <div className="leading-tight">
            <div className="font-display text-xl text-white">{settings.site_name}</div>
            <div className="text-[10px] uppercase tracking-[0.25em] text-[color:var(--gold)]">
              {settings.tagline}
            </div>
          </div>
        </Link>

        <nav className="hidden lg:flex items-center gap-0.5">
          {links.map((l) => {
            const active = location.pathname === l.to;
            return (
              <Link
                key={l.to}
                to={l.to}
                className="group relative px-3 py-2 text-sm text-white/80 transition-colors hover:text-white"
              >
                <span className="relative z-10">{l.label}</span>
                {active && (
                  <motion.span
                    layoutId="nav-underline"
                    className="absolute inset-x-3 bottom-0 h-0.5 rounded-full bg-[color:var(--gold)]"
                    transition={{ type: "spring", stiffness: 380, damping: 30 }}
                  />
                )}
              </Link>
            );
          })}
        </nav>

        <Link
          to="/booking"
          className="hidden lg:inline-flex items-center justify-center rounded-full bg-[color:var(--gold)] px-5 py-2.5 text-sm font-medium text-[color:var(--navy)] transition-all hover:bg-[color:var(--gold-deep)] hover:shadow-gold shrink-0"
        >
          {text("global.nav.consultation")}
        </Link>

        <button
          aria-label={text("global.nav.menu_aria")}
          onClick={() => setOpen((v) => !v)}
          className="lg:hidden inline-flex h-11 w-11 items-center justify-center rounded-full border border-white/10 text-white"
        >
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
            className="lg:hidden overflow-hidden bg-[color:var(--navy-deep)]/98 backdrop-blur-xl"
          >
            <div className="container-px mx-auto flex max-w-7xl flex-col gap-1 py-6">
              {links.map((l, i) => (
                <motion.div
                  key={l.to}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.04 }}
                >
                  <Link
                    to={l.to}
                    className="block rounded-lg px-4 py-3 text-base text-white/85 hover:bg-white/5"
                  >
                    {l.label}
                  </Link>
                </motion.div>
              ))}
              <Link
                to="/booking"
                className="mt-3 inline-flex items-center justify-center rounded-full bg-[color:var(--gold)] px-5 py-3 text-sm font-medium text-[color:var(--navy)]"
              >
                {text("global.nav.booking")}
              </Link>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.header>
  );
}
