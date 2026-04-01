import * as Plot from "@observablehq/plot";
import type { MarkConfig, PlotConfig } from "./types.ts";

/**
 * Render an Observable Plot from a PlotConfig and data rows.
 * Returns an SVG/HTML element.
 */
export function renderPlot(
  config: PlotConfig,
  data: Record<string, unknown>[],
): SVGSVGElement | HTMLElement {
  const marks = config.marks.map((m) => markToPlot(m, data));

  return Plot.plot({
    width: config.width,
    color: config.color_legend ? { legend: true } : undefined,
    marks,
  });
}

function markToPlot(m: MarkConfig, data: Record<string, unknown>[]): Plot.Markish {
  const opts: Record<string, unknown> = { x: m.x, y: m.y, tip: m.tip };
  if (m.fill) opts.fill = m.fill;
  if (m.stroke) opts.stroke = m.stroke;

  switch (m.mark) {
    case "dot":
      return Plot.dot(data, opts);
    case "line-y":
      return Plot.lineY(data, opts);
    case "bar-y":
      return Plot.barY(data, opts);
    case "area-y":
      return Plot.areaY(data, opts);
    case "linear-regression-y":
      return Plot.linearRegressionY(data, opts);
  }
}
