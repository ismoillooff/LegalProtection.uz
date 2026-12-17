import { Briefcase, Building2, FileSignature, Gavel, Home, Scale, Users } from "lucide-react";

const icons = { Briefcase, Building2, FileSignature, Gavel, Home, Scale, Users };

export function ServiceIcon({ name, className }: { name: string; className?: string }) {
  const Icon = icons[name as keyof typeof icons] ?? Scale;
  return <Icon className={className} />;
}
