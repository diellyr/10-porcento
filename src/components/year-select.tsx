"use client";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { yearsWithData } from "@/server/core/catalog-info";

export function YearSelect({ year }: { year: number }) {
  const router = useRouter();
  const path = usePathname();
  const sp = useSearchParams();
  const years = yearsWithData();
  return (
    <label className="inline-flex items-center gap-2 text-sm text-ink-2">
      Ano
      <select
        className="h-10 rounded-lg border border-line bg-surface px-3 text-sm"
        value={year}
        onChange={(e) => { const q = new URLSearchParams(sp.toString()); q.set("ano", e.target.value); router.push(`${path}?${q}`, { scroll: false }); }}
      >
        {years.map((y) => <option key={y}>{y}</option>)}
      </select>
    </label>
  );
}
