import pytest

pytestmark = pytest.mark.backup

_state: dict = {}


@pytest.fixture(scope="module")
def org(make_org):
    return make_org("test-org-schedules", max_backups=10)


@pytest.fixture(scope="module")
def project(make_project, org):
    return make_project(org, "test-project-schedules", max_backups=10)


@pytest.fixture(scope="module")
def branch_id(make_branch, org, project):
    return make_branch(org, project, "test-branch-schedules")


# ---------------------------
# Branch-level schedule tests
# ---------------------------


def test_branch_schedule_create(client, branch_id):
    r = client.post(
        f"backup/branches/{branch_id}/schedule",
        json={
            "rows": [
                {"row_index": 0, "interval": 1, "unit": "h", "retention": 3},
            ]
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "schedule_id" in data
    _state["branch_schedule_id"] = data["schedule_id"]


def test_branch_schedule_list(client, branch_id):
    r = client.get(f"backup/branches/{branch_id}/schedule")
    assert r.status_code == 200
    schedules = r.json()
    assert len(schedules) == 1
    schedule = schedules[0]
    assert schedule["branch_id"] == str(branch_id)
    assert len(schedule["rows"]) == 1
    row = schedule["rows"][0]
    assert row["interval"] == 1
    assert row["unit"] == "h"
    assert row["retention"] == 3


def test_branch_schedule_update(client, branch_id):
    r = client.put(
        f"backup/branches/{branch_id}/schedule",
        json={
            "schedule_id": _state["branch_schedule_id"],
            "rows": [
                {"row_index": 0, "interval": 2, "unit": "h", "retention": 5},
            ],
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"


def test_branch_schedule_list_after_update(client, branch_id):
    r = client.get(f"backup/branches/{branch_id}/schedule")
    assert r.status_code == 200
    schedules = r.json()
    assert len(schedules) == 1
    row = schedules[0]["rows"][0]
    assert row["interval"] == 2
    assert row["retention"] == 5


def test_branch_schedule_delete(client):
    r = client.delete(f"backup/schedule/{_state['branch_schedule_id']}/")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"


def test_branch_schedule_list_empty_after_delete(client, branch_id):
    r = client.get(f"backup/branches/{branch_id}/schedule")
    assert r.status_code == 200
    assert r.json() == []


# ---------------------------
# Org-level schedule tests
# ---------------------------


def test_org_schedule_create(client, org):
    r = client.post(
        f"backup/organizations/{org}/schedule",
        json={
            "rows": [
                {"row_index": 0, "interval": 1, "unit": "d", "retention": 5},
            ]
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "schedule_id" in data
    _state["org_schedule_id"] = data["schedule_id"]


def test_org_schedule_list(client, org):
    r = client.get(f"backup/organizations/{org}/schedule")
    assert r.status_code == 200
    schedules = r.json()
    assert len(schedules) >= 1
    ids = [s["id"] for s in schedules]
    assert _state["org_schedule_id"] in ids


def test_org_schedule_update(client, org):
    r = client.put(
        f"backup/organizations/{org}/schedule",
        json={
            "schedule_id": _state["org_schedule_id"],
            "rows": [
                {"row_index": 0, "interval": 2, "unit": "d", "retention": 7},
            ],
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"


def test_org_schedule_list_after_update(client, org):
    r = client.get(f"backup/organizations/{org}/schedule")
    assert r.status_code == 200
    schedules = r.json()
    target = next(s for s in schedules if s["id"] == _state["org_schedule_id"])
    row = target["rows"][0]
    assert row["interval"] == 2
    assert row["retention"] == 7


def test_org_schedule_delete(client):
    r = client.delete(f"backup/schedule/{_state['org_schedule_id']}/")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"


def test_org_schedule_list_empty_after_delete(client, org):
    r = client.get(f"backup/organizations/{org}/schedule")
    assert r.status_code == 200
    assert r.json() == []
