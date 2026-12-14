import { readFileSync } from "node:fs";
import { expect, test } from "vitest";

import { leaderboardLead } from "../../src/lib/rank-presentation";
import type { LeaderboardDocument } from "../../src/lib/types";

const fixture = new URL("../fixtures/publication/data/leaderboard.json", import.meta.url);
const { leaderboard } = JSON.parse(readFileSync(fixture, "utf8")) as LeaderboardDocument;
const leader = leaderboard[0]!;
const other = leaderboard[1]!;

test("the lead uses published ranks even if a table has been sorted", () => {
  expect(leaderboardLead([])).toBe("");
  expect(leaderboardLead([other, leader])).toContain(leader.model.display_name);
  expect(leaderboardLead([other, leader])).not.toContain(other.model.display_name);
});

test("the lead distinguishes joint winners, exact score ties and rounded lookalikes", () => {
  const peer = { ...other, question_score: leader.question_score };
  expect(leaderboardLead([leader, peer])).toContain("narrower 95% confidence interval");
  expect(leaderboardLead([leader, { ...peer, rank: 1 }])).toContain("share first place");
  expect(leaderboardLead([leader, { ...peer, question_score_confidence_interval: null }]))
    .not.toContain("confidence interval");
  expect(leaderboardLead([leader, { ...peer, question_score: leader.question_score + "1" }]))
    .not.toContain(peer.model.display_name);
});
