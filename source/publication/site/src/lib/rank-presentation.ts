import { number } from "./format";
import type { LeaderboardRow } from "./types";

export const leaderboardLead = (rows: readonly LeaderboardRow[]): string => {
  const leaders = rows.filter(row => row.rank === 1);
  const first = leaders[0];
  if (!first || first.question_score === null) return "";
  const score = number(first.question_score);
  const name = first.model.display_name;
  if (leaders.length > 1) {
    const names = new Intl.ListFormat("en").format(leaders.map(row => row.model.display_name));
    return `${names} share first place with an average question score of ${score}.`;
  }
  const peers = rows.filter(row => row.rank !== null && row.rank > 1 &&
    row.question_score === first.question_score);
  if (peers.length && first.question_score_confidence_interval &&
      peers.every(row => row.question_score_confidence_interval !== null)) {
    const names = new Intl.ListFormat("en").format([name, ...peers.map(row => row.model.display_name)]);
    const width = peers.length === 1 ? "narrower" : "narrowest";
    return `${names} averaged ${score} questions per round. ${name} ranked first with the ${width} 95% confidence interval.`;
  }
  return `${name} ranked first with an average question score of ${score}.`;
};

export const rankPresentation = (
  row: LeaderboardRow,
  rows: readonly LeaderboardRow[],
): { tied: boolean; note: string } => {
  if (row.rank === null) return { tied: false, note: "Unranked" };
  const others = rows.filter((other) => other.model.model_id !== row.model.model_id);
  const tied = others.some((other) => other.rank === row.rank);
  const peers = others.filter((other) =>
    row.question_score !== null && other.question_score === row.question_score &&
    other.rank !== null && other.rank !== row.rank);
  const shared = tied ? `Shared rank ${row.rank}. ` : "";
  if (peers.length > 0 && row.question_score_confidence_interval === null) {
    return { tied, note: `${shared}Same average score; 95% CI unavailable.` };
  }
  if (peers.length === 1) {
    const peer = peers[0]!;
    if (peer.question_score_confidence_interval === null) {
      return { tied, note: `${shared}Same average score as rank ${peer.rank}; 95% CI available.` };
    }
    const direction = row.rank < peer.rank! ? "narrower" : "wider";
    return { tied, note: `${shared}Same average score as rank ${peer.rank}; ${direction} 95% CI.` };
  }
  return { tied, note: peers.length > 1
    ? `${shared}Same average score; rank decided by 95% CI width.`
    : tied ? `Shared rank ${row.rank}. Equal average score and 95% CI width.` : `Rank ${row.rank}` };
};

export const hasScoreTies = (rows: readonly LeaderboardRow[]): boolean =>
  rows.some((row, index) => row.question_score !== null && rows.slice(index + 1)
    .some((other) => other.question_score === row.question_score));
