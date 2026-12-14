import { readFileSync } from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

import type { LeaderboardDocument } from "../../src/lib/types";
import { docsRoot, expectNoViewportOverflow, waitForPublication } from "./support/publication";

const site = "http://127.0.0.1:4174";

for (const edition of ["1.0", "1.1"]) {
  test(`subject scores and unranked reports are readable without JS in ${edition}`, {
    tag: ["@both", "@static-fallback", "@editions"],
  }, async ({ browser, isMobile }) => {
    const data = JSON.parse(readFileSync(path.join(
      docsRoot, "data/editions", edition, "leaderboard.json",
    ), "utf8")) as LeaderboardDocument;
    const page = await browser.newPage({
      javaScriptEnabled: false,
      viewport: { width: isMobile ? 320 : 800, height: 720 },
    });
    try {
      await page.goto(`${site}/editions/${edition}/results/`);
      await expect(page.locator("h1")).toHaveText(`Twenty Questions LLM leaderboard ${edition}`);
      const current = new Set(data.leaderboard.map(row => row.model.model_id));
      const others = data.runs!.filter(row => !current.has(row.model.model_id));
      await expect(page.locator(".other-runs a")).toHaveCount(others.length);
      for (const row of others) {
        await expect(page.locator(`.other-runs a[href="/runs/${row.execution_id}/"]`))
          .toContainText(row.model.display_name);
      }
      const scores = data.subject_scores!;
      const rows = page.locator("#subject-scores tbody tr");
      await expect(rows).toHaveCount(scores.length);
      expect(scores.length).toBeGreaterThan(0);
      for (const [index, score] of scores.entries()) {
        const row = rows.nth(index);
        await expect(row.locator("th")).toHaveText(score.display_name);
        await expect(row.locator(".average")).toHaveText(Number(score.average_questions).toFixed(2));
        const example = score.shortest_solved;
        if (example) {
          await expect(row.locator("a")).toHaveAttribute("href",
            `/runs/${example.execution_id}/subjects/${score.target_id}/episodes/${example.trial_id}/`);
        }
      }
      await expectNoViewportOverflow(page);
    } finally {
      await page.close();
    }
  });
}

test("subject scores keep the latest runs in history mode and open a transcript", {
  tag: ["@both", "@current-data", "@editions"],
}, async ({ page }) => {
  await page.route("https://**/*", route => route.abort());
  await page.goto(`${site}/editions/1.1/results/`);
  await waitForPublication(page);
  const scores = page.locator("#subject-scores");
  const text = await scores.innerText();
  await page.getByRole("button", { name: "All dated runs" }).click();
  await expect(page).toHaveURL(/history=all/);
  await page.locator('a[href="#subject-scores"]').click();
  await expect(scores).toBeInViewport();
  expect(await scores.innerText()).toEqual(text);
  await expectNoViewportOverflow(page);
  const example = scores.locator("tbody a").first();
  const link = await example.getAttribute("href");
  await example.click();
  await expect(page).toHaveURL(site + link);
  await expect(page.locator(".episode-hero")).toBeVisible();
});
