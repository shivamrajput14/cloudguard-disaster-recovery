

BASE_URL = "/api/v1/applications"


def make_payload(root, name="Payment Service", folder="payment"):

    return {
        "name": name,
        "application_type": "local",
        "source_path": str(root / folder / "data"),
        "log_path": str(
            root / folder / "logs" / "application.log"
        ),
        "storage_provider": "local",
        "backup_policy": {
            "interval_minutes": 5,
            "retention_days": 7,
        },
    }


def register(client, root):

    response = client.post(
        BASE_URL,
        json=make_payload(root),
    )

    assert response.status_code == 201

    return response.json()


def test_register_application(api_client):

    client, root = api_client
    data = register(client, root)

    assert data["name"] == "Payment Service"
    assert data["id"]
    assert data["workspace_id"]
    assert data["is_active"] is True
    assert data["protection_status"] == "unprotected"


def test_automatic_policy_creation(api_client):

    client, root = api_client
    data = register(client, root)

    assert data["backup_policy"]["id"]
    assert data["monitoring_policy"]["id"]
    assert data["backup_policy"]["interval_minutes"] == 5
    assert data["backup_policy"]["retention_days"] == 7
    assert data["backup_policy"]["verify_checksum"] is True
    assert data["backup_policy"]["verify_archive"] is True


def test_list_applications(api_client):

    client, root = api_client
    register(client, root)

    response = client.get(BASE_URL)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_multiple_applications(api_client):

    client, root = api_client
    first = register(client, root)

    payload = make_payload(
        root,
        name="Inventory Service",
        folder="inventory",
    )

    payload["backup_policy"]["interval_minutes"] = 10

    response = client.post(BASE_URL, json=payload)

    assert response.status_code == 201

    second = response.json()

    assert first["id"] != second["id"]
    assert first["workspace_id"] == second["workspace_id"]
    assert first["backup_policy"]["id"] != second["backup_policy"]["id"]
    assert second["backup_policy"]["interval_minutes"] == 10

    assert len(client.get(BASE_URL).json()) == 2


def test_duplicate_registration(api_client):

    client, root = api_client
    register(client, root)

    response = client.post(
        BASE_URL,
        json=make_payload(root),
    )

    assert response.status_code == 409
    assert len(client.get(BASE_URL).json()) == 1


def test_invalid_source_path(api_client):

    client, root = api_client
    payload = make_payload(root)

    payload["source_path"] = str(root.parent)

    response = client.post(BASE_URL, json=payload)

    assert response.status_code == 422
    assert client.get(BASE_URL).json() == []


def test_missing_monitoring_log(api_client):

    client, root = api_client
    payload = make_payload(root)

    payload["log_path"] = None

    response = client.post(BASE_URL, json=payload)

    assert response.status_code == 422


def test_invalid_backup_interval(api_client):

    client, root = api_client
    payload = make_payload(root)

    payload["backup_policy"]["interval_minutes"] = 0

    response = client.post(BASE_URL, json=payload)

    assert response.status_code == 422


def test_get_application_details(api_client):

    client, root = api_client
    data = register(client, root)

    response = client.get(f"{BASE_URL}/{data['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == data["id"]


def test_application_not_found(api_client):

    client, root = api_client

    response = client.get(f"{BASE_URL}/missing-id")

    assert response.status_code == 404


def test_validate_application(api_client):

    client, root = api_client
    data = register(client, root)

    response = client.post(
        f"{BASE_URL}/{data['id']}/validate"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "valid"
    assert response.json()["source_accessible"] is True
    assert response.json()["log_accessible"] is True


def test_update_application(api_client):

    client, root = api_client
    data = register(client, root)

    response = client.patch(
        f"{BASE_URL}/{data['id']}",
        json={"description": "Updated description"},
    )

    assert response.status_code == 200
    assert response.json()["description"] == "Updated description"
    assert response.json()["id"] == data["id"]
    assert response.json()["backup_policy"] == data["backup_policy"]


def test_update_unsafe_path(api_client):

    client, root = api_client
    data = register(client, root)

    response = client.patch(
        f"{BASE_URL}/{data['id']}",
        json={"source_path": str(root.parent)},
    )

    assert response.status_code == 422

    current = client.get(
        f"{BASE_URL}/{data['id']}"
    ).json()

    assert current["source_path"] == data["source_path"]


def test_duplicate_application_rename(api_client):

    client, root = api_client
    first = register(client, root)

    response = client.post(
        BASE_URL,
        json=make_payload(
            root,
            name="Inventory Service",
            folder="inventory",
        ),
    )

    assert response.status_code == 201

    response = client.patch(
        f"{BASE_URL}/{first['id']}",
        json={"name": "Inventory Service"},
    )

    assert response.status_code == 409


def test_disable_application(api_client):

    client, root = api_client
    data = register(client, root)

    response = client.delete(
        f"{BASE_URL}/{data['id']}"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["is_active"] is False
    assert result["backup_policy"]["scheduled_backup_enabled"] is False
    assert result["backup_policy"]["emergency_backup_enabled"] is False
    assert result["monitoring_policy"]["monitoring_enabled"] is False

    assert client.get(BASE_URL).json() == []

    response = client.get(
        BASE_URL,
        params={"include_inactive": True},
    )

    assert len(response.json()) == 1


def test_update_inactive_application(api_client):

    client, root = api_client
    data = register(client, root)

    client.delete(f"{BASE_URL}/{data['id']}")

    response = client.patch(
        f"{BASE_URL}/{data['id']}",
        json={"description": "Invalid update"},
    )

    assert response.status_code == 422


def test_workspace_api(api_client):

    client, root = api_client
    data = register(client, root)

    response = client.get("/api/v1/workspaces")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == data["workspace_id"]
