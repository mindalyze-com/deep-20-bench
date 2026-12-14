import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await page.route("https://**/*", (route) => route.abort());
});

test(
  "homepage charts render near the viewport and survive resize and cached navigation",
  { tag: ["@performance", "@desktop", "@smoke"] },
  async ({ page }) => {
    const errors: string[] = [];
    const rendererRequests: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      if (/\/chart-registration-[^/]+\.js$/.test(request.url())) {
        rendererRequests.push(request.url());
      }
    });
    await page.goto("http://127.0.0.1:4174/editions/1.0/", { waitUntil: "networkidle" });
    const canvases = page.locator(".score-dot-plot-canvas");
    await expect(canvases).toHaveCount(2);
    await expect(canvases.locator("svg")).toHaveCount(0);
    await expect(page.locator(".ranking-table tbody tr").first()).toBeAttached();
    expect(rendererRequests).toHaveLength(0);

    await canvases.first().scrollIntoViewIfNeeded();
    await expect(canvases.locator("svg")).toHaveCount(2);
    expect(rendererRequests).toHaveLength(1);
    const firstLabel = canvases.first().locator("svg text").first();
    await expect(firstLabel).toBeVisible();
    await page.setViewportSize({ width: 1100, height: 720 });
    await expect.poll(async () => canvases.first().evaluate((element) => {
      const svg = element.querySelector("svg");
      return Number(svg?.getAttribute("width")) === element.clientWidth;
    })).toBe(true);

    await page.getByRole("navigation", { name: "Primary navigation", exact: true })
      .getByRole("link", { name: "Method", exact: true }).click();
    await expect(page).toHaveURL(/\/methodology\/$/);
    await page.goBack();
    await expect(page).toHaveURL("http://127.0.0.1:4174/editions/1.0/");
    await canvases.first().scrollIntoViewIfNeeded();
    await expect(canvases.locator("svg")).toHaveCount(2);
    await expect(firstLabel).toBeVisible();
    expect(rendererRequests).toHaveLength(1);
    expect(errors).toEqual([]);
  },
);

test(
  "slow charts show progress and a failed download can be retried in place",
  { tag: ["@performance", "@both", "@smoke"] },
  async ({ page }) => {
    const errors: string[] = [];
    const rendererRequests: URL[] = [];
    let finishFirstDownload = (): void => {};
    const firstDownload = new Promise<void>((resolve) => { finishFirstDownload = resolve; });
    page.on("pageerror", (error) => errors.push(error.message));
    await page.route(/\/chart-registration-[^/]+\.js(?:\?.*)?$/, async (route) => {
      rendererRequests.push(new URL(route.request().url()));
      if (rendererRequests.length === 1) {
        await firstDownload;
        await route.abort();
      } else {
        await route.continue();
      }
    });
    await page.goto("http://127.0.0.1:4174/editions/1.0/", { waitUntil: "networkidle" });
    const frame = page.locator(".score-dot-plot-frame--score");
    const chart = frame.locator(".score-dot-plot-canvas");
    await chart.scrollIntoViewIfNeeded();
    await expect.poll(() => rendererRequests.length).toBe(1);
    await expect(frame.getByRole("status")).toHaveText("Loading chart…");
    await expect(chart.locator("svg")).toHaveCount(0);
    finishFirstDownload();

    await expect(frame.getByRole("status")).toHaveText("The chart could not be loaded.");
    await expect(page.locator(".score-dot-plot").getByRole("button", { name: /^Retry .*chart$/ })).toHaveCount(1);
    await expect(chart).toBeHidden();
    await expect(chart.locator("svg")).toHaveCount(0);
    await expect(page.locator(".ranking-table tbody tr").first()).toBeAttached();
    await expect(page.locator(".ranking-table tbody tr a").first())
      .toHaveAttribute("href", /\/editions\/1\.0\/models\//);

    const navigations: string[] = [];
    page.on("framenavigated", (frame) => {
      if (frame === page.mainFrame()) navigations.push(frame.url());
    });
    await frame.getByRole("button", { name: "Retry question score chart" }).click();
    await expect(chart.locator("svg text").first()).toBeVisible();
    await expect(frame.getByRole("status")).toHaveCount(0);
    await page.locator(".score-dot-plot-canvas--width").scrollIntoViewIfNeeded();
    await expect(page.locator(".score-dot-plot-canvas--width svg text").first()).toBeVisible();
    expect(rendererRequests).toHaveLength(2);
    expect(rendererRequests[1]?.pathname).toBe(rendererRequests[0]?.pathname);
    expect(rendererRequests[1]?.searchParams.has("retry")).toBe(true);
    expect(navigations).toEqual([]);
    expect(errors).toEqual([]);
  },
);
