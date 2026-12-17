import { motion } from "framer-motion";
import { Phone } from "lucide-react";
import { useCms, useText } from "@/lib/cms";

export function FloatingCallButton() {
  const { settings } = useCms();
  const text = useText();
  const phoneHref = settings.phone.replace(/[^+\d]/g, "");

  if (!phoneHref) return null;

  return (
    <div className="fixed bottom-5 right-4 z-40 flex items-center gap-3 sm:bottom-7 sm:right-7">
      <motion.div
        initial={{ opacity: 0, x: 18 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ delay: 1, duration: 0.4 }}
        className="hidden rounded-full border border-border bg-white/95 px-4 py-2.5 text-right shadow-[0_12px_40px_rgba(15,29,50,0.16)] backdrop-blur md:block"
      >
        <div className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
          {text("global.call.eyebrow")}
        </div>
        <div className="mt-0.5 text-sm font-semibold text-[color:var(--navy)]">
          {settings.phone}
        </div>
      </motion.div>

      <div className="relative">
        <motion.span
          aria-hidden="true"
          className="absolute inset-0 rounded-full bg-[color:var(--gold)]"
          animate={{ scale: [1, 1.65], opacity: [0.42, 0] }}
          transition={{ duration: 1.8, repeat: Infinity, ease: "easeOut" }}
        />
        <motion.span
          aria-hidden="true"
          className="absolute inset-0 rounded-full border-2 border-[color:var(--gold)]"
          animate={{ scale: [1, 1.38], opacity: [0.65, 0] }}
          transition={{ duration: 1.8, repeat: Infinity, ease: "easeOut", delay: 0.45 }}
        />
        <motion.a
          href={`tel:${phoneHref}`}
          aria-label={`${settings.phone} ${text("global.call.aria_suffix")}`}
          title={settings.phone}
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          whileHover={{ scale: 1.08, rotate: -5 }}
          whileTap={{ scale: 0.94 }}
          transition={{ type: "spring", stiffness: 260, damping: 18 }}
          className="relative flex h-16 w-16 items-center justify-center rounded-full border-4 border-white bg-[color:var(--navy)] text-[color:var(--gold)] shadow-[0_14px_40px_rgba(7,19,38,0.35)] sm:h-[72px] sm:w-[72px]"
        >
          <motion.span
            animate={{ rotate: [0, -12, 12, -8, 8, 0] }}
            transition={{ duration: 0.8, repeat: Infinity, repeatDelay: 2.4 }}
          >
            <Phone className="h-7 w-7 fill-current sm:h-8 sm:w-8" />
          </motion.span>
        </motion.a>
      </div>
    </div>
  );
}
