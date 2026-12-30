import {
  FileSpreadsheet,
  FileText,
  Download
} from "lucide-react";

import {
  useState
} from "react";

import Button from "../common/Button";

import type {
  ReportType,
  ReportFormat
} from "../../types/report";

interface ReportGeneratorProps {
  onGenerate: (
    type: ReportType,
    format: ReportFormat
  ) => Promise<void>;
  generating: boolean;
}

const reportTypes: Array<{
  value: ReportType;
  label: string;
  description: string;
}> = [
  {
    value: "executive",
    label: "Executive Report",
    description:
      "Business KPIs, major trends, critical anomalies, impact and recommendations."
  },
  {
    value: "anomaly",
    label: "Anomaly Report",
    description:
      "Detailed anomaly evidence, severity, contributors and historical patterns."
  },
  {
    value: "data_quality",
    label: "Data Quality Report",
    description:
      "Workbook profiling, quality issues and automated cleaning operations."
  },
  {
    value: "full",
    label: "Full Analysis Report",
    description:
      "Complete analytical package combining performance, anomalies, root causes and recommendations."
  }
];

export default function ReportGenerator({
  onGenerate,
  generating
}: ReportGeneratorProps) {

  const [
    selectedType,
    setSelectedType
  ] = useState<ReportType>(
    "executive"
  );

  const [
    selectedFormat,
    setSelectedFormat
  ] = useState<ReportFormat>(
    "pdf"
  );

  return (
    <div className="report-generator">

      <div className="report-options">

        <div className="report-option-group">

          <div className="report-option-heading">
            Report type
          </div>

          <div className="report-type-list">

            {reportTypes.map(
              (type) => (
                <button
                  key={type.value}
                  className={[
                    "report-type-option",
                    selectedType ===
                      type.value
                      ? "report-type-option--selected"
                      : ""
                  ].join(" ")}
                  onClick={() =>
                    setSelectedType(
                      type.value
                    )
                  }
                >

                  <div className="report-type-radio">
                    <span />
                  </div>

                  <div>
                    <strong>
                      {type.label}
                    </strong>

                    <p>
                      {type.description}
                    </p>
                  </div>

                </button>
              )
            )}

          </div>

        </div>

        <div className="report-option-group">

          <div className="report-option-heading">
            Export format
          </div>

          <div className="report-format-list">

            <button
              className={[
                "report-format-option",
                selectedFormat === "pdf"
                  ? "report-format-option--selected"
                  : ""
              ].join(" ")}
              onClick={() =>
                setSelectedFormat(
                  "pdf"
                )
              }
            >
              <FileText size={17} />

              <span>
                PDF
              </span>
            </button>

            <button
              className={[
                "report-format-option",
                selectedFormat === "xlsx"
                  ? "report-format-option--selected"
                  : ""
              ].join(" ")}
              onClick={() =>
                setSelectedFormat(
                  "xlsx"
                )
              }
            >
              <FileSpreadsheet size={17} />

              <span>
                Excel
              </span>
            </button>

            <button
              className={[
                "report-format-option",
                selectedFormat === "csv"
                  ? "report-format-option--selected"
                  : ""
              ].join(" ")}
              onClick={() =>
                setSelectedFormat(
                  "csv"
                )
              }
            >
              <Download size={17} />

              <span>
                CSV
              </span>
            </button>

          </div>

        </div>

      </div>

      <div className="report-generator-footer">

        <div>
          <strong>
            Ready to generate
          </strong>

          <span>
            {reportTypes.find(
              (item) =>
                item.value ===
                selectedType
            )?.label}
            {" · "}
            {selectedFormat.toUpperCase()}
          </span>
        </div>

        <Button
          disabled={generating}
          onClick={() =>
            onGenerate(
              selectedType,
              selectedFormat
            )
          }
        >
          <Download size={15} />

          {generating
            ? "Generating..."
            : "Generate report"}
        </Button>

      </div>

    </div>
  );
}