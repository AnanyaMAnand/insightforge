import { CheckCircle2, ShieldCheck, Info } from "lucide-react";

interface CleaningReportProps {
  operations?: CleaningEntry[];
  cleaning_log?: CleaningEntry[];
}

interface CleaningEntry {
  step?: string;
  name?: string;
  action?: string;
  description?: string;
  details?: string;
  impact?: string;
}

export default function CleaningReport({ operations = [], cleaning_log = [] }: CleaningReportProps) {
  const items = cleaning_log.length > 0 ? cleaning_log : operations;

  return (
    <div className="space-y-3">
      {items.length === 0 ? (
        <div className="flex items-center gap-3 bg-emerald-500/10 border border-emerald-500/30 p-4 rounded-xl text-emerald-300 text-xs">
          <CheckCircle2 size={18} />
          <div>
            <strong>No corrective cleaning was required</strong>
            <p className="text-slate-400 mt-0.5">The dataset passed all quality checks clean.</p>
          </div>
        </div>
      ) : (
        items.map((item, index) => (
          <div
            className="bg-slate-900 border border-slate-800 p-4 rounded-xl flex flex-col md:flex-row md:items-center justify-between gap-3 text-xs"
            key={index}
          >
            <div className="flex items-start gap-3">
              <div className="p-2 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 mt-0.5 shrink-0">
                <ShieldCheck size={16} />
              </div>
              <div>
                <strong className="text-slate-200 text-sm block">
                  {item.step || item.name || "Cleaning Operation"}
                </strong>
                <span className="text-slate-300 font-medium block mt-0.5">
                  {item.action || item.description}
                </span>
                {item.details && (
                  <span className="text-slate-400 text-[11px] block mt-1">
                    Details: {item.details}
                  </span>
                )}
              </div>
            </div>

            {item.impact && (
              <div className="bg-slate-950 border border-slate-800 px-3 py-1.5 rounded-lg text-emerald-400 font-medium text-right shrink-0 flex items-center gap-1.5">
                <Info size={13} className="text-emerald-500" />
                <span>Impact: {item.impact}</span>
              </div>
            )}
          </div>
        ))
      )}
    </div>
  );
}