from datasette import Response
from ..router import router, check_permission
from ..page_data import IndexPageData, EditorPageData, SavedPlot
from ..internal_db import InternalDB


@router.GET("/(?P<database>[^/]+)/-/plot$")
@check_permission()
async def plot_index(datasette, request, database: str):
    """List all saved plots."""
    db = InternalDB(datasette.get_internal_database())
    saved_plots = await db.list_plots()

    can_edit = bool(request.actor)
    page_data = IndexPageData(
        database_name=database,
        saved_plots=saved_plots,
        can_edit=can_edit,
    )

    return Response.html(
        await datasette.render_template(
            "plot_base.html",
            {
                "page_title": "Plots",
                "entrypoint": "src/pages/index/index.ts",
                "page_data": page_data.model_dump(),
            },
        )
    )


@router.GET("/(?P<database>[^/]+)/-/plot/new$")
@check_permission()
async def plot_editor_new(datasette, request, database: str):
    """Create a new plot."""
    db = InternalDB(datasette.get_internal_database())
    saved_plots = await db.list_plots()

    table = request.args.get("table")
    sql = request.args.get("sql")

    # If a table is specified, get its columns
    columns = []
    if table:
        try:
            database_obj = datasette.get_database(database)
            cols = await database_obj.table_columns(table)
            columns = cols
        except Exception:
            pass

    can_edit = bool(request.actor)
    page_data = EditorPageData(
        database_name=database,
        table_name=table,
        sql=sql,
        columns=columns,
        can_edit=can_edit,
        saved_plots=saved_plots,
    )

    return Response.html(
        await datasette.render_template(
            "plot_base.html",
            {
                "page_title": "New Plot",
                "entrypoint": "src/pages/editor/index.ts",
                "page_data": page_data.model_dump(),
            },
        )
    )


@router.GET("/(?P<database>[^/]+)/-/plot/(?P<plot_id>[A-Za-z0-9]+)$")
@check_permission()
async def plot_editor_edit(datasette, request, database: str, plot_id: str):
    """Edit an existing saved plot."""
    db = InternalDB(datasette.get_internal_database())
    saved_plot = await db.get_plot(plot_id)
    if saved_plot is None:
        return Response.text("Plot not found", status=404)

    saved_plots = await db.list_plots()

    table = request.args.get("table") or None
    columns = []
    if table:
        try:
            database_obj = datasette.get_database(database)
            cols = await database_obj.table_columns(table)
            columns = cols
        except Exception:
            pass

    can_edit = bool(request.actor)
    page_data = EditorPageData(
        database_name=database,
        table_name=table,
        columns=columns,
        plot=saved_plot.config,
        plot_id=saved_plot.id,
        can_edit=can_edit,
        saved_plots=saved_plots,
    )

    return Response.html(
        await datasette.render_template(
            "plot_base.html",
            {
                "page_title": f"Edit Plot: {saved_plot.title}",
                "entrypoint": "src/pages/editor/index.ts",
                "page_data": page_data.model_dump(),
            },
        )
    )
