import json
from python_ulid import ULID
from .page_data import PlotConfig, SavedPlot


class InternalDB:
    def __init__(self, internal_db):
        self.db = internal_db

    async def list_plots(self) -> list[SavedPlot]:
        def read(conn):
            rows = conn.execute(
                "SELECT id, title, config, actor_id, created_at, updated_at "
                "FROM datasette_plot_saved_plots ORDER BY updated_at DESC"
            ).fetchall()
            return [
                SavedPlot(
                    id=row[0],
                    title=row[1],
                    config=PlotConfig(**json.loads(row[2])),
                    actor_id=row[3],
                    created_at=row[4],
                    updated_at=row[5],
                )
                for row in rows
            ]

        return await self.db.execute_write_fn(read)

    async def get_plot(self, plot_id: str) -> SavedPlot | None:
        def read(conn):
            row = conn.execute(
                "SELECT id, title, config, actor_id, created_at, updated_at "
                "FROM datasette_plot_saved_plots WHERE id = ?",
                [plot_id],
            ).fetchone()
            if row is None:
                return None
            return SavedPlot(
                id=row[0],
                title=row[1],
                config=PlotConfig(**json.loads(row[2])),
                actor_id=row[3],
                created_at=row[4],
                updated_at=row[5],
            )

        return await self.db.execute_write_fn(read)

    async def create_plot(
        self, title: str, config: PlotConfig, actor_id: str
    ) -> str:
        def write(conn):
            plot_id = str(ULID())
            conn.execute(
                "INSERT INTO datasette_plot_saved_plots (id, title, config, actor_id) "
                "VALUES (?, ?, ?, ?)",
                [plot_id, title, json.dumps(config.model_dump()), actor_id],
            )
            return plot_id

        return await self.db.execute_write_fn(write)

    async def update_plot(
        self, plot_id: str, title: str, config: PlotConfig
    ) -> SavedPlot | None:
        def write(conn):
            conn.execute(
                "UPDATE datasette_plot_saved_plots "
                "SET title = ?, config = ?, updated_at = strftime('%Y-%m-%dT%H:%M:%f', 'now') "
                "WHERE id = ?",
                [title, json.dumps(config.model_dump()), plot_id],
            )

        await self.db.execute_write_fn(write)
        return await self.get_plot(plot_id)

    async def delete_plot(self, plot_id: str) -> bool:
        def write(conn):
            cursor = conn.execute(
                "DELETE FROM datasette_plot_saved_plots WHERE id = ?", [plot_id]
            )
            return cursor.rowcount > 0

        return await self.db.execute_write_fn(write)
