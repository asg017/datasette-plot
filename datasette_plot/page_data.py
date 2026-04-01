from pydantic import BaseModel


class MarkConfig(BaseModel):
    """Configuration for a single Observable Plot mark."""

    mark: str  # "dot", "line-y", "bar-y", "area-y", "linear-regression-y"
    x: str
    y: str
    fill: str | None = None
    stroke: str | None = None
    tip: bool = True


class PlotConfig(BaseModel):
    """Full plot configuration, storable in internal DB."""

    id: str | None = None
    title: str = ""
    marks: list[MarkConfig] = []
    width: int = 800
    color_legend: bool = True


class SavedPlot(BaseModel):
    """A saved plot record from internal DB."""

    id: str
    title: str
    config: PlotConfig
    actor_id: str
    created_at: str
    updated_at: str


class IndexPageData(BaseModel):
    """Page data for the plot manager index page."""

    database_name: str
    saved_plots: list[SavedPlot] = []
    can_edit: bool = False


class EditorPageData(BaseModel):
    """Page data for the plot editor page."""

    database_name: str
    table_name: str | None = None
    sql: str | None = None
    columns: list[str] = []
    plot: PlotConfig = PlotConfig()
    plot_id: str | None = None
    saved_plots: list[SavedPlot] = []
    can_edit: bool = False


# List all page data models for typegen export
__exports__ = [IndexPageData, EditorPageData]
