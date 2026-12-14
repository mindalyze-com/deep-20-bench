import type { init } from "echarts/core";
import rendererUrl from "virtual:chart-renderer-url";

export type ChartRenderer = typeof init;

let renderer: Promise<ChartRenderer> | undefined;
let failed = false;
let retries = 0;

export const loadChartRenderer = (retry = false): Promise<ChartRenderer> => {
  if (renderer !== undefined && !(failed && retry)) return renderer;
  const url = new URL(rendererUrl, document.baseURI);
  // Browsers can retain a failed import in the current page's module map.
  if (failed) url.searchParams.set("retry", String(++retries));
  failed = false;
  renderer = import(/* @vite-ignore */ url.href)
    .then((module: typeof import("./chart-registration")) => module.init)
    .catch((error: unknown) => {
      failed = true;
      throw error;
    });
  return renderer;
};
