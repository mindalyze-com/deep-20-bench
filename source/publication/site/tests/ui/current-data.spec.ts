import { readFileSync } from "node:fs";
import path from "node:path";

import { expect, test } from "@playwright/test";
import type { ComparisonDocument, ModelIndexDocument } from "../../src/lib/types";
import { splitModelName } from "../../src/lib/model-name";

import {
  derivePublicationPaths,
  docsRoot,
  expectNoViewportOverflow,
  waitForPublication,
} from "./support/publication";

const { episodePath, runPath, subjectPath } = derivePublicationPaths(
  path.join(docsRoot, "data"),
);

test("narrow phone score dots leave their confidence intervals visible", {
  tag: ["@current-data", "@mobile", "@smoke", "@editions"],
}, async ({ page }) => {
  await page.route("https://**/*", (route) => route.abort());
  await page.setViewportSize({ width: 320, height: 650 });
  await page.goto("http://127.0.0.1:4174/editions/1.1/results/");
  await page.getByRole("link", { name: "Score chart" }).click();
  const plot = page.locator(".score-dot-plot-canvas--score svg");
  await expect(plot).toBeVisible();
  const intervals = await plot.evaluate((svg) => {
    const markerColor = getComputedStyle(document.documentElement)
      .getPropertyValue("--role-guesser").trim();
    const dots = [...svg.querySelectorAll(`[fill="${markerColor}"]`)].slice(0, 2);
    return [...svg.querySelectorAll('path[stroke-width="2.6"]')].slice(0, 2)
      .map((line, index) => {
        const interval = line.getBoundingClientRect();
        const dot = dots[index]?.getBoundingClientRect();
        return { width: interval.width, gap: (dot?.top ?? interval.bottom) - interval.bottom };
      });
  });
  expect(intervals).toHaveLength(2);
  for (const interval of intervals) {
    expect(interval.width).toBeGreaterThan(0);
    expect(interval.gap).toBeGreaterThan(5);
  }
});

test("every current model opens from the model index and returns to it", {
  tag: ["@current-data", "@both", "@smoke"],
}, async ({ page, browserName }) => {
  test.setTimeout(90_000);
  const index = JSON.parse(readFileSync(path.join(
    docsRoot, "data/editions/1.1/models.json"), "utf8")) as ModelIndexDocument;
  const errors: string[] = [];
  page.on("pageerror", error => errors.push(error.message));
  await page.goto("http://127.0.0.1:4174/editions/1.1/models/");
  await expect(page.locator(".model-index-table tbody tr")).toHaveCount(index.models.length);
  for (const entry of index.models) {
    // WebKit caps pushState and replaceState calls within a sliding ten-second window.
    // Pace this automated tour of every model so the browser accepts all navigations.
    if (browserName === "webkit") await page.waitForTimeout(500);
    await page.locator(`.model-index-table a[href$="/models/${entry.slug}/"]`).click();
    await expect(page.locator(".model-page h1")).toContainText(splitModelName(entry.model.display_name).displayName);
    await expect(page.locator(".model-page .run-callout")).toHaveAttribute("href", `/runs/${entry.execution_id}/`);
    await expectNoViewportOverflow(page);
    await page.getByRole("link", { name: "All models →", exact: true }).click();
    await expect(page.locator(".model-index-table tbody tr")).toHaveCount(index.models.length);
  }
  expect(errors).toEqual([]);
});

test("comparison keeps sub-cent per-round costs visible on narrow phones and desktop", {
  tag: ["@current-data", "@both", "@smoke"],
}, async ({ page }, testInfo) => {
  const comparison = JSON.parse(readFileSync(path.join(
    docsRoot, "data/editions/1.1/compare.json"), "utf8")) as ComparisonDocument;
  const cheap = comparison.models.find(model => {
    const cost = Number(model.result.guesser_cost_per_episode_usd);
    return cost >= 0.0001 && cost < 0.005;
  });
  if (cheap === undefined) throw new Error("A published sub-cent model cost is required.");
  const other = comparison.models.find(model => model !== cheap)!;
  await page.goto(`http://127.0.0.1:4174/editions/1.1/results/compare/?runs=${other.result.execution_id},${cheap.result.execution_id}`);
  await expect(page.locator(".compare-selections li")).toHaveCount(2);
  const cost = page.locator('[data-metric="model-cost"] td strong').last();
  await expect(cost).toHaveText(`$${Number(cheap.result.guesser_cost_per_episode_usd).toFixed(4)}`);
  for (const width of [320, 390, 1280]) {
    await page.setViewportSize({ width, height: 844 });
    const table = page.getByRole("region", { name: "Main metric comparison", exact: true });
    await expect.poll(() => table.evaluate(element => element.scrollWidth - element.clientWidth)).toBeLessThanOrEqual(1);
    const bounds = (await table.boundingBox())!;
    const value = (await cost.boundingBox())!;
    expect(value.x).toBeGreaterThan(bounds.x);
    expect(value.x + value.width).toBeLessThanOrEqual(bounds.x + bounds.width);
    await expectNoViewportOverflow(page);
  }
  if (testInfo.project.name.startsWith("mobile")) await page.setViewportSize({ width: 390, height: 844 });
  await page.locator(".compare-main-table").screenshot({ path: testInfo.outputPath("comparison-costs.png") });
  await page.locator('[data-metric="model-cost"]').screenshot({ path: testInfo.outputPath("comparison-cost-row.png") });
});

test(
  "the generated publication loads each dynamic page template",
  { tag: ["@current-data", "@desktop", "@smoke"] },
  async ({ page }) => {
    const browserErrors: string[] = [];
    const failedResponses: string[] = [];
    page.on("console", (message) => {
      if (message.type() === "error") browserErrors.push(message.text());
    });
    page.on("pageerror", (error) => browserErrors.push(error.message));
    page.on("response", (response) => {
      if (response.status() >= 400) {
        failedResponses.push(`${response.status()} ${response.url()}`);
      }
    });

    for (const routePath of ["", "results/", runPath, subjectPath, episodePath]) {
      await page.goto(routePath);
      await waitForPublication(page);
      await expect(page.locator("h1").first()).toBeVisible();
    }

    expect(browserErrors).toEqual([]);
    expect(failedResponses).toEqual([]);
  },
);

test("a dated report stays on the same subject and round when switching dates", {
  tag: ["@current-data", "@editions", "@both"],
}, async ({ page }) => {
  const latest = "/runs/BX-20260909-B-0003-experimental-M0022-002/";
  const earlier = "/runs/BX-20260907-B-0003-experimental-M0022-002/";
  const subject = "subjects/T-0001/";
  const round = subject + "episodes/trial-001/";
  await page.goto("http://127.0.0.1:4174/editions/1.1/models/gpt-6-astra-high/");
  await expect(page.locator(".run-callout")).toBeInViewport();
  await expect(page.locator(".recent-runs a").first()).toHaveAttribute("href", latest);
  await expect(page.locator(".recent-runs a").nth(1)).toHaveAttribute("href", earlier);
  await page.locator(".run-callout").click();
  await page.locator(`a[href="${latest}${subject}"]:visible`).first().click();
  await page.locator(`.episode-list a[href="${latest}${round}"]`).first().click();
  await expect(page.locator(".episode-hero")).toBeVisible();
  await page.locator(".run-history-picker button").first().click();
  const dialog = page.getByRole("dialog", { name: "Test runs" });
  await dialog.locator(`a[href="${earlier}${round}"]`).click();
  await expect(page).toHaveURL("http://127.0.0.1:4174" + earlier + round);
  await expect(dialog).toBeHidden();
  await expect(page.locator(".run-history-picker button time")).toHaveText("7 Sep 2026");
  await expect(page.locator(`.drilldown-bar a[href="${earlier}${subject}"]:visible`)).toHaveCount(1);
  await page.getByRole("button", { name: "Last turn ↓" }).click();
  await expect(page.locator(".turn").last()).toBeInViewport();
  await expectNoViewportOverflow(page);
});

test("model search, report links and section shortcuts work on narrow screens", {
  tag: ["@current-data", "@both", "@editions"],
}, async ({ page }, testInfo) => {
  if (testInfo.project.name.startsWith("mobile")) await page.setViewportSize({ width: 320, height: 650 });
  const base = "http://127.0.0.1:4174/editions/1.1/";
  await page.goto(base + "models/");
  const input = page.getByRole("searchbox", { name: "Find a model" });
  await input.fill("no matching model");
  await expect(page.getByText(/No matching models/)).toBeVisible();
  await input.fill("gpt-6 astra");
  const row = page.locator(".model-index-table tbody tr");
  await expect(row).toHaveCount(1);
  await expect(row.locator(".run-table-action")).toHaveAttribute("href", "/runs/BX-20260909-B-0003-experimental-M0022-002/");
  await expectNoViewportOverflow(page);
  await row.locator("th a").click();
  await page.locator('.model-sections a[href="#history"]').click();
  await expect(page.locator(".run-history-table")).toBeInViewport();
  await expectNoViewportOverflow(page);
  await page.locator(".compare-dates").click();
  await expect(page.locator(".compare-main-table .open-report")).toHaveCount(2);
  await page.locator('a[href="#compare-rounds"]').click();
  await expect(page.locator("#compare-rounds")).toBeInViewport();
  await expectNoViewportOverflow(page);
  for (const [path, anchor] of [["results/", "#score-chart"], ["results/cost/", "#run-list"]] as const) {
    await page.goto(base + path);
    await waitForPublication(page);
    await page.locator(`.run-selection a[href="${anchor}"]`).click();
    await expect(page.locator(anchor)).toBeInViewport();
    await expectNoViewportOverflow(page);
  }
});
