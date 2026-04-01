import os
from datasette import hookimpl
from datasette.permissions import Action
from datasette_vite import vite_entry
from sqlite_utils import Database as SqliteUtilsDatabase

from .router import router, PLOT_ACCESS_ACTION
from .internal_migrations import internal_migrations

# Import route modules to trigger registration on the shared router
from .routes import pages, api

_ = (pages, api)

VITE_DEV_PATH = os.environ.get("DATASETTE_PLOT_VITE_PATH")

try:
    from datasette_sidebar.hookspecs import SidebarApp

    _has_sidebar = True
except ImportError:
    _has_sidebar = False


@hookimpl
def register_routes():
    return router.routes()


@hookimpl
def extra_template_vars(datasette):
    entry = vite_entry(
        datasette=datasette,
        plugin_package="datasette_plot",
        vite_dev_path=VITE_DEV_PATH,
    )
    return {"datasette_plot_vite_entry": entry}


@hookimpl
def register_actions(datasette):
    return [
        Action(
            name=PLOT_ACCESS_ACTION,
            description="Can access datasette-plot features",
        ),
    ]


@hookimpl
async def startup(datasette):
    def migrate(connection):
        db = SqliteUtilsDatabase(connection)
        internal_migrations.apply(db)

    await datasette.get_internal_database().execute_write_fn(migrate)


@hookimpl
def database_actions(datasette, actor, database):
    async def inner():
        if await datasette.allowed(action=PLOT_ACCESS_ACTION, actor=actor):
            return [
                {
                    "href": datasette.urls.path(f"/{database}/-/plot"),
                    "label": "Plots",
                }
            ]
        return []

    return inner


@hookimpl
def table_actions(datasette, actor, database, table):
    async def inner():
        if await datasette.allowed(action=PLOT_ACCESS_ACTION, actor=actor):
            return [
                {
                    "href": datasette.urls.path(
                        f"/{database}/-/plot/new?table={table}"
                    ),
                    "label": "Plot this table",
                }
            ]
        return []

    return inner


if _has_sidebar:

    @hookimpl
    def datasette_sidebar_apps(datasette):
        def href(db):
            if db:
                return f"/{db}/-/plot"
            databases = [
                name for name in datasette.databases if name != "_internal"
            ]
            if len(databases) == 1:
                return f"/{databases[0]}/-/plot"
            return None

        return [
            SidebarApp(
                label="Plots",
                description="Saved Observable Plot visualizations",
                href=href,
                icon='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
                color="#e377c2",
            ),
        ]
