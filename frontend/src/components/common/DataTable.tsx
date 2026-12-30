import type {
  ReactNode
} from "react";

export interface DataTableColumn<T> {
  key: string;
  label: string;
  render?: (
    row: T
  ) => ReactNode;
  align?: "left" | "right" | "center";
}

interface DataTableProps<T> {
  columns: DataTableColumn<T>[];
  rows: T[];
  rowKey: (
    row: T,
    index: number
  ) => string;
}

export default function DataTable<T>({
  columns,
  rows,
  rowKey
}: DataTableProps<T>) {

  return (
    <div className="table-container">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map(
              (column) => (
                <th
                  key={column.key}
                  style={{
                    textAlign:
                      column.align ??
                      "left"
                  }}
                >
                  {column.label}
                </th>
              )
            )}
          </tr>
        </thead>

        <tbody>
          {rows.map(
            (row, index) => (
              <tr
                key={rowKey(
                  row,
                  index
                )}
              >
                {columns.map(
                  (column) => (
                    <td
                      key={column.key}
                      style={{
                        textAlign:
                          column.align ??
                          "left"
                      }}
                    >
                      {column.render
                        ? column.render(row)
                        : String(
                            (
                              row as Record<
                                string,
                                unknown
                              >
                            )[column.key] ??
                            ""
                          )}
                    </td>
                  )
                )}
              </tr>
            )
          )}
        </tbody>
      </table>
    </div>
  );
}