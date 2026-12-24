export function StatsCard({
  label,
  value,
  sublabel,
}: {
  label: string;
  value: number | string;
  sublabel?: string;
}) {
  return (
    <div className="rounded-xl border border-[#E5E7EB] bg-white p-5">
      <p className="text-xs font-medium text-[#64748B]">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight text-[#111827]">{value}</p>
      {sublabel ? <p className="mt-1 text-xs text-[#94A3B8]">{sublabel}</p> : null}
    </div>
  );
}
