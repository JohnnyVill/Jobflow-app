import pytest
import pytest_asyncio


@pytest_asyncio.fixture
async def mixed_application_ids(client, auth_headers):
    ids = []
    for index, status in enumerate(["rejected", "interview", "offer", "interview"]):
        response = await client.post(
            "/applications",
            headers=auth_headers,
            json={"company": f"Company {index}", "position": "Engineer", "status": status},
        )
        assert response.status_code == 200
        ids.append(response.json()["id"])
    return ids


@pytest.mark.parametrize(
    ("params", "expected_indices"),
    [
        ({}, [0, 1, 2, 3]),
        ({"status": "interview"}, [1, 3]),
        ({"status": "rejected"}, [0]),
        ({"status": "offer"}, [2]),
        ({"status": "applied"}, []),
        ({"status": "interview", "offset": 1, "limit": 1}, [3]),
        ({"status": "interview", "limit": 1}, [1]),
    ],
)
async def test_application_status_filter(
    client, auth_headers, mixed_application_ids, params, expected_indices
):
    response = await client.get("/applications", headers=auth_headers, params=params)
    assert response.status_code == 200
    expected_ids = [mixed_application_ids[i] for i in expected_indices]
    assert [row["id"] for row in response.json()] == expected_ids


async def test_invalid_status_filter(client, auth_headers):
    response = await client.get(
        "/applications", headers=auth_headers, params={"status": "invalid"}
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "status"]


async def test_status_filter_requires_login(client):
    response = await client.get("/applications", params={"status": "interview"})
    assert response.status_code == 401
