import {
  ArrowDown,
  ArrowUp,
  Minus
} from "lucide-react";

import type {
  UpDownRow
} from "../../types/analysis";

interface UpDownMatrixProps {
  rows: UpDownRow[];
}

function formatNumber(
  value: number
): string {

  const absolute =
    Math.abs(value);

  if (absolute >= 1_000_000) {
    return `${(
      value / 1_000_000
    ).toFixed(2)}M`;
  }

  if (absolute >= 1_000) {
    return `${(
      value / 1_000
    ).toFixed(1)}K`;
  }

  return value.toLocaleString(
    undefined,
    {
      maximumFractionDigits: 2
    }
  );
}

export default function UpDownMatrix({
  rows
}: UpDownMatrixProps) {

  const visible =
    rows.slice(0, 12);

  if (visible.length === 0) {
    return (
      <div className="matrix-empty">
        No dimensional comparison is
        available for the latest analysis.
      </div>
    );
  }

  return (
    <div className="table-container">

      <table className="data-table matrix-table">

        <thead>
          <tr>
            <th>
              Dimension
            </th>

            <th>
              Metric
            </th>

            <th align="right">
              Current
            </th>

            <th align="right">
              Previous
            </th>

            <th align="right">
              Change
            </th>

            <th align="center">
              Status
            </th>
          </tr>
        </thead>

        <tbody>

          {visible.map(
            (row, index) => {

              const positive =
                row.change_percent > 0;

              const negative =
                row.change_percent < 0;

              return (
                <tr
                  key={[
                    row.dimension,
                    row.value,
                    row.metric,
                    index
                  ].join("-")}
                >

                  <td>
                    <div className="matrix-dimension">
                      <strong>
                        {row.value}
                      </strong>

                      <span>
                        {row.dimension}
                      </span>
                    </div>
                  </td>

                  <td>
                    {row.metric}
                  </td>

                  <td
                    className="mono-value"
                    style={{
                      textAlign: "right"
                    }}
                  >
                    {formatNumber(
                      row.current
                    )}
                  </td>

                  <td
                    className="mono-value"
                    style={{
                      textAlign: "right"
                    }}
                  >
                    {formatNumber(
                      row.previous
                    )}
                  </td>

                  <td
                    className={[
                      "mono-value",
                      positive
                        ? "text-positive"
                        : negative
                          ? "text-negative"
                          : "text-muted"
                    ].join(" ")}
                    style={{
                      textAlign: "right"
                    }}
                  >
                    {positive
                      ? "+"
                      : ""}
                    {row.change_percent.toFixed(
                      1
                    )}
                    %
                  </td>

                  <td
                    style={{
                      textAlign: "center"
                    }}
                  >
                    <span
                      className={[
                        "matrix-status",
                        positive
                          ? "matrix-status--up"
                          : negative
                            ? "matrix-status--down"
                            : "matrix-status--flat"
                      ].join(" ")}
                      title={
                        positive
                          ? "Improved"
                          : negative
                            ? "Declined"
                            : "No material change"
                      }
                    >
                      {positive ? (
                        <ArrowUp
                          size={14}
                        />
                      ) : negative ? (
                        <ArrowDown
                          size={14}
                        />
                      ) : (
                        <Minus
                          size={14}
                        />
                      )}
                    </span>
                  </td>

                </tr>
              );
            }
          )}

        </tbody>

      </table>

    </div>
  );
}