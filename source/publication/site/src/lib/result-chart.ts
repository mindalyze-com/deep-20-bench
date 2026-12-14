import { runLabel } from "./run-selection";
import type { RouteLocationRaw } from "vue-router";

import { confidenceIntervalLabel, number } from "./format";
import { modelSummaryRoute } from "./route-location";
import type { LeaderboardRow } from "./types";

export interface ScoreDot {
  modelId: string;
  label: string;
  value: number;
  display: string;
  confidenceLower?: number;
  confidenceUpper?: number;
  confidenceDisplay?: string;
  detail?: string;
  link?: RouteLocationRaw;
}

export const leaderboardScoreDot = (
  row: LeaderboardRow,
  detail?: string,
): ScoreDot => {
  const interval = row.question_score_confidence_interval;
  return {
    modelId: row.execution_id ?? row.model.model_id,
    label: runLabel(row.model.display_name, row.completed_at),
    value: Number(row.question_score ?? 0),
    display: number(row.question_score),
    confidenceLower: interval === null ? undefined : Number(interval.lower),
    confidenceUpper: interval === null ? undefined : Number(interval.upper),
    confidenceDisplay:
      interval === null ? undefined : confidenceIntervalLabel(interval),
    detail,
    link: row.execution_id === null ? undefined : modelSummaryRoute(row.model.model_id, row.execution_id),
  };
};

// Scale the dots with the plotting area, keeping one size for every row.
export const scoreMarkerSize = (plotWidth: number): number =>
  Math.max(6, Math.min(12, Math.round(plotWidth / 24)));

// Extend both caps past the dot even when the interval is narrower than the dot.
export const scoreIntervalLines = (left: number, right: number, y: number, dotSize: number) => {
  const cap = Math.max(6, dotSize / 2 + 2);
  return [
    { x1: left, y1: y, x2: right, y2: y },
    { x1: left, y1: y - cap, x2: left, y2: y + cap },
    { x1: right, y1: y - cap, x2: right, y2: y + cap },
  ];
};

export const questionScoreChartSummary =
  "Lower is better. The blue dot shows the average question score. The line through it shows the 95% confidence interval (CI) for that average. The side plot shows each CI width in three equal bands.";

export const questionScoreRankingRule =
  "Models rank by exact average score, then by narrower 95% confidence interval (CI). Equal scores and CI widths share a rank.";
