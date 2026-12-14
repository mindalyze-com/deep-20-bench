<script setup lang="ts">
import type {
  DefaultLabelFormatterCallbackParams as CallbackDataParams,
  EChartsOption,
} from "echarts";
import { computed } from "vue";

import ChartAccessibleData, {
  type ChartAccessibleItem,
} from "@/components/ChartAccessibleData.vue";
import ChartModelKey, {
  type ChartModelKeyItem,
} from "@/components/ChartModelKey.vue";
import { chartValueAxis, niceAxis } from "@/lib/chart-axis";
import ChartFrame from "@/components/ChartFrame.vue";
import { scatterSeriesPresentation } from "@/lib/chart-series";
import { chartTooltipStyle, readChartTheme } from "@/lib/chart-theme";
import {
  chartTooltipItem,
  chartTooltipPrimary,
  chartTooltipRunLink,
  chartTooltipTitle,
} from "@/lib/chart-tooltip";
import type { ReliabilityChartItem } from "@/lib/reliability-chart";
import {
  chartAnimationEnabled,
  chartFont,
  chartFontWeightBold,
  chartTextSize,
  chartValueDomain,
  escapeHtml,
} from "@/lib/use-responsive-echart";
import { useLinkedEChart } from "@/lib/use-linked-echart";

const props = defineProps<{
  items: ReliabilityChartItem[];
}>();

const chartHeight = computed(() => 430);
// Round axis ends keep the first and last labels on tick values.
const widthAxis = (mobile: boolean) => {
  const domain = chartValueDomain(props.items.map((item) => item.intervalWidth));
  return niceAxis(domain.minimum, domain.maximum, mobile ? 4 : 6);
};
const scoreAxis = (mobile: boolean) => {
  const domain = chartValueDomain(props.items.map((item) => item.score));
  return niceAxis(domain.minimum, domain.maximum, mobile ? 4 : 6);
};
// Each dot shows its stability rank, which matches the # column of the table below
// and the numbered key on phones, so crowded points stay identifiable.
const modelKeyItems = computed<ChartModelKeyItem[]>(() =>
  props.items.map((item) => ({
    key: item.label,
    label: `${item.reliabilityRank}. ${item.label}`,
    detail: `${item.scoreDisplay} questions · CI width ${item.intervalWidthDisplay}`,
    link: item.link,
  })),
);
const accessibleItems = computed<ChartAccessibleItem[]>(() =>
  props.items.map((item) => ({
    key: item.label,
    label: item.label,
    description: `${item.label}: score ${item.scoreDisplay} questions; CI width ${item.intervalWidthDisplay} questions; stability rank ${item.reliabilityRank}.`,
    link: item.link,
  })),
);

const chartLabel = (label: string): string =>
  label.replace(/\s+\([^)]*\)$/, "");

const labelPosition = (
  item: ReliabilityChartItem,
  maximumWidth: number,
): "top" | "right" | "bottom" | "left" => {
  if (item.intervalWidth === maximumWidth) return "left";
  if ([2, 5].includes(item.reliabilityRank)) return "left";
  if ([3, 7].includes(item.reliabilityRank)) return "top";
  if ([4, 8].includes(item.reliabilityRank)) return "bottom";
  return "right";
};

const pointData = () => {
  const maximumWidth = Math.max(
    ...props.items.map((item) => item.intervalWidth),
  );
  return props.items.map((item) => ({
    name: item.label,
    value: [item.intervalWidth, item.score],
    label: {
      position: labelPosition(item, maximumWidth),
    },
  }));
};

const tooltip = (
  parameters: CallbackDataParams | CallbackDataParams[],
): string => {
  const item = chartTooltipItem(parameters, props.items);
  if (item === undefined) return "";
  const theme = readChartTheme();
  return [
    '<div style="min-width:200px;max-width:290px;padding:3px 2px">',
    chartTooltipTitle(theme, item.label),
    chartTooltipPrimary(theme, `${item.scoreDisplay} questions`),
    `<span style="display:block;margin-top:6px;color:${theme.inkSoft};font-size:.78rem;font-weight: var(--font-weight-semibold)">CI width ${escapeHtml(item.intervalWidthDisplay)} questions</span>`,
    `<span style="display:block;margin-top:5px;color:${theme.muted};font-size:.75rem">95% CI ${escapeHtml(item.confidenceDisplay)} · stability rank ${item.reliabilityRank}</span>`,
    `<span style="display:block;margin-top:5px;color:${theme.muted};font-size:.75rem">Lower-left is better</span>`,
    chartTooltipRunLink(theme, item.link !== undefined),
    "</div>",
  ].join("");
};

const chartOption = (width: number): EChartsOption => {
  const mobile = width < 620;
  const theme = readChartTheme();
  const axisFontSize = chartTextSize(width, 9, 11);
  return {
    animation: chartAnimationEnabled(),
    animationDuration: 480,
    aria: {
      enabled: true,
      description: `Question score and stability across rounds on these subjects. Lower-left is better: lower question score and smaller CI width. ${props.items
        .map(
          (item) =>
            `${item.label}, score ${item.scoreDisplay}, CI width ${item.intervalWidthDisplay}`,
        )
        .join(". ")}.`,
    },
    grid: {
      top: mobile ? 26 : 34,
      right: mobile ? 18 : 42,
      bottom: mobile ? 64 : 70,
      left: mobile ? 58 : 76,
    },
    tooltip: {
      ...chartTooltipStyle(theme, 10),
      trigger: "item",
      confine: true,
      formatter: tooltip,
    },
    xAxis: {
      ...chartValueAxis(
        theme,
        axisFontSize,
        "CI width · lower is better",
        mobile ? 43 : 48,
        (value) =>
          value.toLocaleString("en-US", { maximumFractionDigits: 1 }),
      ),
      min: widthAxis(mobile).min,
      max: widthAxis(mobile).max,
      interval: widthAxis(mobile).interval,
    },
    yAxis: {
      ...chartValueAxis(
        theme,
        axisFontSize,
        "Question score",
        mobile ? 40 : 51,
      ),
      min: scoreAxis(mobile).min,
      max: scoreAxis(mobile).max,
      interval: scoreAxis(mobile).interval,
    },
    series: [
      {
        name: "Models",
        type: "scatter",
        data: pointData(),
        symbolSize: 19,
        cursor: props.items.some((item) => item.link !== undefined)
          ? "pointer"
          : "default",
        ...scatterSeriesPresentation(
          theme,
          width,
          mobile,
          theme.results.stability,
          true,
          (parameters) => chartLabel(parameters.name),
          false,
        ),
      },
      {
        name: "Stability rank",
        type: "scatter",
        silent: true,
        tooltip: { show: false },
        data: props.items.map((item) => ({
          name: item.label,
          value: [item.intervalWidth, item.score],
        })),
        symbolSize: 19,
        itemStyle: { color: "transparent" },
        label: {
          show: true,
          position: "inside",
          color: "#ffffff",
          fontFamily: chartFont,
          fontSize: 9,
          fontWeight: chartFontWeightBold,
          formatter: (parameters: CallbackDataParams): string =>
            String(props.items.find((item) => item.label === parameters.name)?.reliabilityRank ?? ""),
        },
        labelLayout: { hideOverlap: false },
        z: 3,
      },
    ],
  };
};

const { chartElement, loadState, retry } = useLinkedEChart({
  height: chartHeight,
  items: () => props.items,
  option: chartOption,
});
void chartElement;
</script>

<template>
  <figure class="scatter-chart reliability-scatter">
    <figcaption class="scatter-chart-caption">
      <span>Lower-left is better</span>
      <span>Numbers match the table rank. Select a point to open the model's results.</span>
    </figcaption>
    <ChartFrame :state="loadState" @retry="retry">
      <div
        ref="chartElement"
        class="scatter-chart-canvas reliability-scatter-canvas"
        :style="{ height: `${chartHeight}px` }"
      ></div>
    </ChartFrame>
    <ChartModelKey :items="modelKeyItems" color="var(--result-stability)" />
    <ChartAccessibleData
      label="Question score and stability data"
      :items="accessibleItems"
    />
  </figure>
</template>
