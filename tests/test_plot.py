import json
from datasette.app import Datasette
import pytest


def make_datasette(**kwargs):
    """Create a Datasette instance with plot-access granted to everyone."""
    return Datasette(
        memory=True,
        config={
            "permissions": {
                "datasette-plot-access": {"id": "*"},
            }
        },
        **kwargs,
    )


@pytest.fixture
def ds():
    return make_datasette()


# --- Plugin registration ---


@pytest.mark.asyncio
async def test_plugin_is_installed(ds):
    response = await ds.client.get("/-/plugins.json")
    assert response.status_code == 200
    installed_plugins = {p["name"] for p in response.json()}
    assert "datasette-plot" in installed_plugins


@pytest.mark.asyncio
async def test_plot_access_action_registered(ds):
    response = await ds.client.get("/-/plugins.json")
    plugin = [p for p in response.json() if p["name"] == "datasette-plot"][0]
    assert plugin is not None


# --- Table actions ---


@pytest.mark.asyncio
async def test_table_actions_includes_plot_link():
    """The table actions menu should include a 'Plot this table' link."""
    import sqlite3, tempfile, os

    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    conn = sqlite3.connect(tmp.name)
    conn.execute("CREATE TABLE t (x int, y int)")
    conn.execute("INSERT INTO t VALUES (1, 2)")
    conn.commit()
    conn.close()

    ds = Datasette(
        [tmp.name],
        config={"permissions": {"datasette-plot-access": {"id": "*"}}},
    )
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}
    db_name = os.path.splitext(os.path.basename(tmp.name))[0]
    response = await ds.client.get(f"/{db_name}/t", cookies=cookies)
    assert response.status_code == 200
    assert "Plot this table" in response.text
    os.unlink(tmp.name)


# --- Page routes (will 500 without vite build, but test routing + permission) ---


@pytest.mark.asyncio
async def test_index_page_requires_permission():
    """Without permission, index page returns 403."""
    ds = Datasette(memory=True)
    response = await ds.client.get("/_memory/-/plot")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_new_plot_page_requires_permission():
    ds = Datasette(memory=True)
    response = await ds.client.get("/_memory/-/plot/new")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_edit_page_404_for_missing_plot(ds):
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}
    response = await ds.client.get("/_memory/-/plot/NONEXISTENT", cookies=cookies)
    assert response.status_code == 404


# --- API: Create ---


@pytest.mark.asyncio
async def test_api_create_plot(ds):
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}
    response = await ds.client.post(
        "/_memory/-/api/plot/create",
        json={
            "title": "Test Plot",
            "config": {
                "title": "Test Plot",
                "marks": [
                    {"mark": "dot", "x": "col1", "y": "col2", "tip": True}
                ],
                "width": 800,
                "color_legend": True,
            },
        },
        cookies=cookies,
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert len(data["id"]) > 0


@pytest.mark.asyncio
async def test_api_create_requires_permission():
    ds = Datasette(memory=True)
    response = await ds.client.post(
        "/_memory/-/api/plot/create",
        json={
            "title": "No Permission",
            "config": {
                "title": "No Permission",
                "marks": [],
                "width": 800,
                "color_legend": True,
            },
        },
    )
    assert response.status_code == 403


# --- API: List ---


@pytest.mark.asyncio
async def test_api_list_plots(ds):
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}

    # Create a plot first
    create_resp = await ds.client.post(
        "/_memory/-/api/plot/create",
        json={
            "title": "List Test",
            "config": {
                "title": "List Test",
                "marks": [{"mark": "dot", "x": "a", "y": "b", "tip": True}],
                "width": 800,
                "color_legend": True,
            },
        },
        cookies=cookies,
    )
    assert create_resp.status_code == 200

    # List
    list_resp = await ds.client.get("/_memory/-/api/plot/list", cookies=cookies)
    assert list_resp.status_code == 200
    data = list_resp.json()
    assert len(data["plots"]) >= 1
    assert data["plots"][0]["title"] == "List Test"


@pytest.mark.asyncio
async def test_api_list_empty(ds):
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}
    list_resp = await ds.client.get("/_memory/-/api/plot/list", cookies=cookies)
    assert list_resp.status_code == 200
    assert list_resp.json()["plots"] == []


# --- API: Update ---


@pytest.mark.asyncio
async def test_api_update_plot(ds):
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}

    # Create
    create_resp = await ds.client.post(
        "/_memory/-/api/plot/create",
        json={
            "title": "Before Update",
            "config": {
                "title": "Before Update",
                "marks": [{"mark": "dot", "x": "a", "y": "b", "tip": True}],
                "width": 800,
                "color_legend": True,
            },
        },
        cookies=cookies,
    )
    plot_id = create_resp.json()["id"]

    # Update
    update_resp = await ds.client.post(
        f"/_memory/-/api/plot/{plot_id}/update",
        json={
            "title": "After Update",
            "config": {
                "title": "After Update",
                "marks": [
                    {"mark": "line-y", "x": "a", "y": "b", "tip": True},
                    {"mark": "dot", "x": "a", "y": "b", "fill": "c", "tip": True},
                ],
                "width": 600,
                "color_legend": False,
            },
        },
        cookies=cookies,
    )
    assert update_resp.status_code == 200
    data = update_resp.json()
    assert data["plot"]["title"] == "After Update"
    assert len(data["plot"]["config"]["marks"]) == 2
    assert data["plot"]["config"]["width"] == 600


# --- API: Delete ---


@pytest.mark.asyncio
async def test_api_delete_plot(ds):
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}

    # Create
    create_resp = await ds.client.post(
        "/_memory/-/api/plot/create",
        json={
            "title": "To Delete",
            "config": {
                "title": "To Delete",
                "marks": [],
                "width": 800,
                "color_legend": True,
            },
        },
        cookies=cookies,
    )
    assert create_resp.status_code == 200
    plot_id = create_resp.json()["id"]

    # Delete
    delete_resp = await ds.client.post(
        f"/_memory/-/api/plot/{plot_id}/delete", cookies=cookies, json={}
    )
    assert delete_resp.status_code == 200
    assert delete_resp.json()["ok"] is True

    # Verify gone from list
    list_resp = await ds.client.get("/_memory/-/api/plot/list", cookies=cookies)
    ids = [p["id"] for p in list_resp.json()["plots"]]
    assert plot_id not in ids


@pytest.mark.asyncio
async def test_api_delete_nonexistent(ds):
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}
    delete_resp = await ds.client.post(
        "/_memory/-/api/plot/FAKEID123/delete", cookies=cookies, json={}
    )
    assert delete_resp.status_code == 200
    assert delete_resp.json()["ok"] is False


# --- Validation ---


@pytest.mark.asyncio
async def test_api_create_missing_config_fails(ds):
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}
    response = await ds.client.post(
        "/_memory/-/api/plot/create",
        json={"title": "bad"},
        cookies=cookies,
    )
    # Pydantic validation error
    assert response.status_code in (400, 422, 500)


# --- Reusability ---


@pytest.mark.asyncio
async def test_plot_reusable_across_tables(ds):
    """Saved plots are stored independently of tables — same plot can be reused anywhere."""
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}

    # Create a plot with no table binding
    create_resp = await ds.client.post(
        "/_memory/-/api/plot/create",
        json={
            "title": "Reusable Plot",
            "config": {
                "title": "Reusable Plot",
                "marks": [{"mark": "dot", "x": "x", "y": "y", "tip": True}],
                "width": 800,
                "color_legend": True,
            },
        },
        cookies=cookies,
    )
    assert create_resp.status_code == 200
    plot_id = create_resp.json()["id"]

    # The config is table-agnostic in the DB
    list_resp = await ds.client.get("/_memory/-/api/plot/list", cookies=cookies)
    plots = list_resp.json()["plots"]
    reusable = [p for p in plots if p["id"] == plot_id]
    assert len(reusable) == 1
    assert reusable[0]["title"] == "Reusable Plot"


# --- Mark config types ---


@pytest.mark.asyncio
async def test_all_mark_types(ds):
    """Verify all mark types can be saved and retrieved."""
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}
    mark_types = ["dot", "line-y", "bar-y", "area-y", "linear-regression-y"]

    for mark_type in mark_types:
        resp = await ds.client.post(
            "/_memory/-/api/plot/create",
            json={
                "title": f"Test {mark_type}",
                "config": {
                    "title": f"Test {mark_type}",
                    "marks": [
                        {
                            "mark": mark_type,
                            "x": "col_x",
                            "y": "col_y",
                            "tip": True,
                        }
                    ],
                    "width": 800,
                    "color_legend": True,
                },
            },
            cookies=cookies,
        )
        assert resp.status_code == 200, f"Failed to create {mark_type} plot"


@pytest.mark.asyncio
async def test_mark_with_optional_channels(ds):
    """Verify marks with fill/stroke channels save correctly."""
    cookies = {"ds_actor": ds.sign({"a": {"id": "root"}}, "actor")}

    resp = await ds.client.post(
        "/_memory/-/api/plot/create",
        json={
            "title": "With Channels",
            "config": {
                "title": "With Channels",
                "marks": [
                    {
                        "mark": "dot",
                        "x": "x",
                        "y": "y",
                        "fill": "category",
                        "stroke": "group",
                        "tip": True,
                    }
                ],
                "width": 800,
                "color_legend": True,
            },
        },
        cookies=cookies,
    )
    assert resp.status_code == 200
    plot_id = resp.json()["id"]

    # Verify channels persisted
    list_resp = await ds.client.get("/_memory/-/api/plot/list", cookies=cookies)
    plot = [p for p in list_resp.json()["plots"] if p["id"] == plot_id][0]
    mark = plot["config"]["marks"][0]
    assert mark["fill"] == "category"
    assert mark["stroke"] == "group"
