from app.main import app


def test_v1_routes_are_documented_and_legacy_routes_remain_available():
    route_paths = {route.path for route in app.routes}
    documented_paths = app.openapi()["paths"]

    assert "/api/v1/datasets" in documented_paths
    assert "/api/v1/upload" in documented_paths
    assert "/api/v1/health" in documented_paths
    assert "/api/datasets" in route_paths
    assert "/api/upload" in route_paths
    assert "/api/settings" in route_paths
    assert "/health" in route_paths
    assert "/api/datasets" not in documented_paths


def test_all_existing_api_routers_are_mounted_under_v1():
    documented_paths = app.openapi()["paths"]

    expected_paths = {
        "/api/v1/datasets/{dataset_id}/analyze",
        "/api/v1/datasets/{dataset_id}/anomalies",
        "/api/v1/datasets/{dataset_id}/performance",
        "/api/v1/datasets/{dataset_id}/reports",
        "/api/v1/datasets/{dataset_id}/chat",
        "/api/v1/settings",
    }

    assert expected_paths <= documented_paths.keys()
