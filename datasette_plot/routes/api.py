from typing import Annotated
from datasette import Response
from datasette_plugin_router import Body
from pydantic import BaseModel

from ..router import router, check_permission
from ..page_data import PlotConfig, SavedPlot
from ..internal_db import InternalDB


class CreatePlotRequest(BaseModel):
    title: str
    config: PlotConfig


class CreatePlotResponse(BaseModel):
    id: str


class UpdatePlotRequest(BaseModel):
    title: str
    config: PlotConfig


class UpdatePlotResponse(BaseModel):
    plot: SavedPlot


class ListPlotsResponse(BaseModel):
    plots: list[SavedPlot]


class DeletePlotResponse(BaseModel):
    ok: bool


@router.GET("/(?P<database>[^/]+)/-/api/plot/list$", output=ListPlotsResponse)
@check_permission()
async def api_list_plots(datasette, request, database: str):
    db = InternalDB(datasette.get_internal_database())
    plots = await db.list_plots()
    return Response.json({"plots": [p.model_dump() for p in plots]})


@router.POST("/(?P<database>[^/]+)/-/api/plot/create$", output=CreatePlotResponse)
@check_permission()
async def api_create_plot(
    datasette,
    request,
    database: str,
    body: Annotated[CreatePlotRequest, Body()],
):
    actor_id = request.actor.get("id", "anonymous") if request.actor else "anonymous"
    db = InternalDB(datasette.get_internal_database())
    plot_id = await db.create_plot(
        title=body.title, config=body.config, actor_id=actor_id
    )
    return Response.json({"id": plot_id})


@router.POST(
    "/(?P<database>[^/]+)/-/api/plot/(?P<plot_id>[A-Za-z0-9]+)/update$",
    output=UpdatePlotResponse,
)
@check_permission()
async def api_update_plot(
    datasette,
    request,
    database: str,
    plot_id: str,
    body: Annotated[UpdatePlotRequest, Body()],
):
    db = InternalDB(datasette.get_internal_database())
    plot = await db.update_plot(plot_id=plot_id, title=body.title, config=body.config)
    if plot is None:
        return Response.json({"error": "Plot not found"}, status=404)
    return Response.json({"plot": plot.model_dump()})


@router.POST(
    "/(?P<database>[^/]+)/-/api/plot/(?P<plot_id>[A-Za-z0-9]+)/delete$",
    output=DeletePlotResponse,
)
@check_permission()
async def api_delete_plot(datasette, request, database: str, plot_id: str):
    db = InternalDB(datasette.get_internal_database())
    ok = await db.delete_plot(plot_id)
    return Response.json({"ok": ok})
