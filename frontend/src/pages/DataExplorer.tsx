import { useState, useEffect } from "react";
import { Search, Database, CheckCircle2, RefreshCw, ChevronLeft, ChevronRight, Filter } from "lucide-react";
import PageHeader from "../components/layout/PageHeader";
import { getExplorerData } from "../services/analysis";
import { useCurrentDataset } from "../hooks/useDataset";

export default function DataExplorer() {
  const datasets = useCurrentDataset();
  const datasetId = datasets.dataset?.id;

  const [mode, setMode] = useState<"cleaned" | "raw">("cleaned");
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [searchInput, setSearchInput] = useState("");
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    if (!datasetId) {
      setData(null);
      setLoading(false);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await getExplorerData(datasetId, mode, page, 50, search);
      setData(res);
    } catch (err: any) {
      setError(err.message || "Failed to load dataset explorer.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [datasetId, mode, page, search]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    setSearch(searchInput);
  };

  return (
    <div className="page-container">
      <PageHeader
        title="Underlying Data Explorer"
        description="Inspect raw versus AI-cleaned data records, column data types, missing value frequencies, and perform keyword filtering."
      />

      {/* Control Bar */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
        {/* Toggle Mode */}
        <div className="bg-slate-900 border border-slate-800 p-1 rounded-xl flex gap-1">
          <button
            onClick={() => { setMode("cleaned"); setPage(1); }}
            className={`px-4 py-2 rounded-lg text-xs font-semibold flex items-center gap-2 transition-all ${
              mode === "cleaned"
                ? "bg-emerald-600 text-white shadow-md shadow-emerald-900/30"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <CheckCircle2 className="w-3.5 h-3.5" />
            AI-Cleaned Data
          </button>
          <button
            onClick={() => { setMode("raw"); setPage(1); }}
            className={`px-4 py-2 rounded-lg text-xs font-semibold flex items-center gap-2 transition-all ${
              mode === "raw"
                ? "bg-slate-700 text-white"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <Database className="w-3.5 h-3.5" />
            Raw Ingested Data
          </button>
        </div>

        {/* Search */}
        <form onSubmit={handleSearchSubmit} className="flex gap-2 w-full md:w-80">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder="Search dataset records..."
              className="w-full bg-slate-900 border border-slate-800 rounded-xl pl-9 pr-4 py-2 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-emerald-500 transition-colors"
            />
          </div>
          <button
            type="submit"
            className="bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-2 rounded-xl text-xs font-medium border border-slate-700 flex items-center gap-1"
          >
            <Filter className="w-3.5 h-3.5" />
            Filter
          </button>
        </form>
      </div>

      {error && (
        <div className="bg-rose-500/10 border border-rose-500/30 text-rose-300 p-4 rounded-xl text-xs mb-6">
          ⚠️ {error}
        </div>
      )}

      {/* Column Schema Stats Cards */}
      {data?.columns && (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3 mb-6">
          {data.columns.map((col: any) => (
            <div key={col.name} className="bg-slate-900 border border-slate-800/80 rounded-xl p-3 text-xs">
              <div className="text-slate-400 font-mono text-[11px] truncate mb-1" title={col.name}>
                {col.name}
              </div>
              <div className="flex items-center justify-between text-slate-300">
                <span className="bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded text-[10px] uppercase">
                  {col.dtype}
                </span>
                <span className="text-[10px] text-slate-400">
                  {col.distinct_count} unique
                </span>
              </div>
              {col.missing_count > 0 && (
                <div className="text-[10px] text-amber-400 mt-1">
                  ⚠️ {col.missing_count} missing
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Data Grid Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl mb-6">
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left border-collapse">
            <thead>
              <tr className="bg-slate-950 text-slate-400 border-b border-slate-800">
                <th className="py-3 px-4 font-semibold text-slate-500">#</th>
                {data?.columns?.map((col: any) => (
                  <th key={col.name} className="py-3 px-4 font-semibold whitespace-nowrap">
                    {col.name}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr>
                  <td colSpan={(data?.columns?.length || 1) + 1} className="py-12 text-center text-slate-500">
                    <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-emerald-400" />
                    Fetching data records...
                  </td>
                </tr>
              ) : data?.rows?.length === 0 ? (
                <tr>
                  <td colSpan={(data?.columns?.length || 1) + 1} className="py-12 text-center text-slate-500">
                    No matching records found.
                  </td>
                </tr>
              ) : (
                data?.rows?.map((row: any, i: number) => (
                  <tr key={i} className="border-b border-slate-800/50 hover:bg-slate-800/40 text-slate-300 transition-colors">
                    <td className="py-2.5 px-4 font-mono text-[11px] text-slate-500">
                      {(page - 1) * 50 + i + 1}
                    </td>
                    {data?.columns?.map((col: any) => (
                      <td key={col.name} className="py-2.5 px-4 whitespace-nowrap max-w-xs truncate">
                        {row[col.name] !== "" && row[col.name] !== null ? (
                          String(row[col.name])
                        ) : (
                          <span className="text-slate-600 italic">null</span>
                        )}
                      </td>
                    ))}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Bar */}
        {data && (
          <div className="flex items-center justify-between px-6 py-3 bg-slate-950 border-t border-slate-800 text-xs text-slate-400">
            <div>
              Showing <span className="text-slate-200 font-medium">{(page - 1) * 50 + 1}</span> to{" "}
              <span className="text-slate-200 font-medium">
                {Math.min(page * 50, data.total_rows)}
              </span>{" "}
              of <span className="text-slate-200 font-medium">{data.total_rows.toLocaleString()}</span> records
            </div>
            <div className="flex items-center gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage((p) => p - 1)}
                className="bg-slate-900 border border-slate-800 hover:bg-slate-800 disabled:opacity-40 px-3 py-1.5 rounded-lg flex items-center gap-1 transition-colors"
              >
                <ChevronLeft className="w-3.5 h-3.5" /> Previous
              </button>
              <span className="font-mono text-slate-300">
                {page} / {data.total_pages}
              </span>
              <button
                disabled={page >= data.total_pages}
                onClick={() => setPage((p) => p + 1)}
                className="bg-slate-900 border border-slate-800 hover:bg-slate-800 disabled:opacity-40 px-3 py-1.5 rounded-lg flex items-center gap-1 transition-colors"
              >
                Next <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
