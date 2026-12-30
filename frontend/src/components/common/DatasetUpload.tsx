import { useRef, useState } from "react";
import { FileSpreadsheet, LoaderCircle, Upload, X } from "lucide-react";
import { setActiveDatasetId, useAnalyzeDataset, useUploadDataset } from "../../hooks/useDataset";

export default function DatasetUpload({ open, onClose }: { open: boolean; onClose: () => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const upload = useUploadDataset();
  const analyze = useAnalyzeDataset();

  if (!open) return null;

  const busy = upload.isPending || analyze.isPending;

  const submit = async () => {
    if (!file) {
      return setError("Choose a CSV or Excel workbook to start analysis.");
    }

    setError(null);

    try {
      const result = await upload.mutateAsync(file);
      await analyze.mutateAsync(result.dataset.id);
      setActiveDatasetId(result.dataset.id);
      setFile(null);
      onClose();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "The dataset could not be analyzed.");
    }
  };

  return (
    <div
      className="upload-modal-backdrop"
      role="presentation"
      onMouseDown={event => event.target === event.currentTarget && !busy && onClose()}
    >
      <section
        className="upload-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="upload-title"
      >
        <div className="upload-modal-header">
          <div>
            <span>NEW ANALYSIS</span>
            <h2 id="upload-title">Upload a dataset to begin analysis</h2>
            <p>
              Start with your CSV, XLSX, XLS, or JSON dataset, then review insights, anomalies,
              and executive recommendations.
            </p>
          </div>
          <button
            className="icon-button"
            onClick={onClose}
            disabled={busy}
            aria-label="Close upload dialog"
          >
            <X size={17} />
          </button>
        </div>

        <button
          className={`upload-dropzone ${file ? "upload-dropzone--ready" : ""}`}
          onClick={() => inputRef.current?.click()}
          disabled={busy}
        >
          <FileSpreadsheet size={26} />
          <div>
            <strong>{file ? file.name : "Drag & drop or browse to upload"}</strong>
            <span>
              {file
                ? `${Math.ceil(file.size / 1024)} KB ready for analysis`
                : "Supported formats: .csv, .xlsx, .xls, .json, .tsv"}
            </span>
          </div>
          <span className="upload-dropzone-action">
            <Upload size={14} /> Browse files
          </span>
        </button>

        <input
          ref={inputRef}
          className="visually-hidden"
          type="file"
          accept=".csv,.xlsx,.xls,.json,.tsv,text/csv,application/json,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.ms-excel"
          onChange={event => {
            const selected = event.target.files?.[0] ?? null;
            setFile(selected);
            setError(null);
          }}
        />


        {error && (
          <p className="upload-error" role="alert">
            {error}
          </p>
        )}

        <div className="upload-modal-footer">
          <span>
            Analysis is performed on the uploaded dataset and uses deterministic
            statistical evidence; no raw data is sent to AI.
          </span>
          <button className="if-button if-button--primary if-button--md" onClick={submit} disabled={busy}>
            {busy ? (
              <>
                <LoaderCircle className="spin" size={15} /> Running analysis…
              </>
            ) : (
              <>
                <Upload size={15} /> Upload & analyze
              </>
            )}
          </button>
        </div>
      </section>
    </div>
  );
}
