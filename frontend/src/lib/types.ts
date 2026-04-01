/** Mark types supported by the plot editor. */
export type MarkType =
  | "dot"
  | "line-y"
  | "bar-y"
  | "area-y"
  | "linear-regression-y";

/** Configuration for a single Observable Plot mark. */
export interface MarkConfig {
  mark: MarkType;
  x: string;
  y: string;
  fill?: string | null;
  stroke?: string | null;
  tip: boolean;
}

/** Full plot configuration. */
export interface PlotConfig {
  id?: string | null;
  title: string;
  marks: MarkConfig[];
  width: number;
  color_legend: boolean;
}

/** A saved plot record. */
export interface SavedPlot {
  id: string;
  title: string;
  config: PlotConfig;
  actor_id: string;
  created_at: string;
  updated_at: string;
}

export const MARK_TYPE_LABELS: Record<MarkType, string> = {
  dot: "Dot",
  "line-y": "Line (Y)",
  "bar-y": "Bar (Y)",
  "area-y": "Area (Y)",
  "linear-regression-y": "Linear Regression (Y)",
};

export const MARK_TYPES = Object.keys(MARK_TYPE_LABELS) as MarkType[];

export function defaultMark(columns: string[]): MarkConfig {
  const [x, y] = interestingColumns(columns);
  return { mark: "dot", x: x ?? columns[0] ?? "", y: y ?? columns[1] ?? "", tip: true };
}

/** Pick first two numeric-looking columns as defaults. */
function interestingColumns(columns: string[]): [string | undefined, string | undefined] {
  let x: string | undefined;
  let y: string | undefined;
  for (const col of columns) {
    if (col === "rowid" || col === "id") continue;
    if (!x) {
      x = col;
    } else if (!y) {
      y = col;
      break;
    }
  }
  return [x, y];
}
