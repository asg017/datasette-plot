from sqlite_utils import Database
from sqlite_migrate import Migrations

internal_migrations = Migrations("datasette-plot.internal")


@internal_migrations()
def m001_initial(db: Database):
    db.executescript(
        """
        CREATE TABLE datasette_plot_saved_plots (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL DEFAULT '',
            config TEXT NOT NULL,
            actor_id TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f', 'now')),
            updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f', 'now'))
        );
    """
    )
