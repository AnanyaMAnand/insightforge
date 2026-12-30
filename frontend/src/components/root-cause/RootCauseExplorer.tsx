import {
  ArrowDownRight,
  ArrowUpRight,
  Search
} from "lucide-react";

import ContributionChart
  from "./ContributionChart";

import DrillDownPanel
  from "./DrillDownPanel";

import type {
  RootCauseAnalysis
} from "../../types/analysis";

interface RootCauseExplorerProps {
  analysis: RootCauseAnalysis;
  selectedPath: string[];
  onSelectDimension: (
    dimension: string
  ) => void;
  onReset: () => void;
}

export default function RootCauseExplorer({
  analysis,
  selectedPath,
  onSelectDimension,
  onReset
}: RootCauseExplorerProps) {

  const negative =
    analysis.deviation_percent < 0;

  const selectedDimension =
    analysis.dimensions.find(
      (dimension) =>
        dimension.dimension ===
        selectedPath[
          selectedPath.length - 1
        ]
    );

  const visibleContributors =
    selectedDimension
      ? selectedDimension.values
      : analysis.contributors;

  return (
    <div className="root-cause-explorer">

      <div className="root-cause-header">

        <div>

          <div className="root-cause-kicker">
            ROOT CAUSE EXPLORER
          </div>

          <h2>
            {analysis.metric}
            {" "}
            <span>
              {negative
                ? "declined"
                : "increased"}
            </span>
          </h2>

          <div className="root-cause-subtitle">
            {analysis.period}
            {" · "}
            {Math.abs(
              analysis.deviation_percent
            ).toFixed(1)}
            % deviation
          </div>

        </div>

        <div
          className={
            negative
              ? "root-cause-direction root-cause-direction--down"
              : "root-cause-direction root-cause-direction--up"
          }
        >
          {negative ? (
            <ArrowDownRight size={19} />
          ) : (
            <ArrowUpRight size={19} />
          )}
        </div>

      </div>

      <div className="root-cause-workspace">

        <div className="root-cause-left">

          <div className="surface">

            <div className="panel-header">

              <div>
                <h3 className="section-title">
                  Contribution by dimension
                </h3>

                <div className="section-subtitle">
                  Ranked by calculated contribution
                  to the observed deviation.
                </div>
              </div>

              <Search
                size={16}
                color="var(--color-slate-400)"
              />

            </div>

            <ContributionChart
              contributors={
                visibleContributors
              }
            />

          </div>

        </div>

        <div className="root-cause-right">

          <DrillDownPanel
            dimensions={
              analysis.dimensions
            }
            selectedPath={
              selectedPath
            }
            onSelect={(dimension) =>
              onSelectDimension(
                dimension.dimension
              )
            }
            onReset={onReset}
          />

        </div>

      </div>

      <div className="root-cause-evidence">

        <div className="section-header">

          <div>
            <h3 className="section-title">
              Evidence chain
            </h3>

            <div className="section-subtitle">
              Why the engine ranked these
              contributors.
            </div>
          </div>

        </div>

        <div className="evidence-chain">

          {analysis.evidence.map(
            (item, index) => (
              <div
                className="evidence-chain-row"
                key={`${item.label}-${index}`}
              >

                <div className="evidence-chain-number">
                  {index + 1}
                </div>

                <div>
                  <strong>
                    {item.label}
                  </strong>

                  <p>
                    {item.description}
                  </p>
                </div>

              </div>
            )
          )}

        </div>

      </div>

    </div>
  );
}