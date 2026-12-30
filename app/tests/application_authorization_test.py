import pytest_asyncio


@pytest_asyncio.fixture
async def separate_applications(client, auth_headers):
    credentials = {
        "email": "other-applicant@example.com",
        "password": "synthetic-test-password",
    }
    registration = await client.post("/auth/register", json=credentials)
    assert registration.status_code == 200
    login = await client.post("/auth/login", json=credentials)
    assert login.status_code == 200
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    accounts = []
    for headers, company in (
        (auth_headers, "First Test Company"),
        (other_headers, "Second Test Company"),
    ):
        creation = await client.post(
            "/applications",
            json={"company": company, "position": "Engineer", "status": "applied"},
            headers=headers,
        )
        assert creation.status_code == 200
        accounts.append((headers, creation.json()["id"]))

    return accounts


async def test_status_filter_only_returns_owned_applications(client, separate_applications):
    for headers, application_id in separate_applications:
        response = await client.get("/applications", params={"status": "applied"}, headers=headers)
        assert response.status_code == 200
        assert [row["id"] for row in response.json()] == [application_id]
async def test_application_list_requires_login(client):
    response = await client.get("/applications")
    assert response.status_code == 401


async def test_application_list_filters_by_owner_before_pagination(client, separate_applications):
    # Alternate owners so a page of global IDs would include another user's row.
    owners = [(headers, [application_id]) for headers, application_id in separate_applications]
    for index in range(2):
        for headers, ids in owners:
            response = await client.post(
                "/applications",
                headers=headers,
                json={"company": f"Company {index}", "position": "Engineer", "status": "applied"},
            )
            assert response.status_code == 200
            ids.append(response.json()["id"])

    for headers, ids in owners:
        for params, expected in (
            ({}, ids),
            ({"limit": 2}, ids[:2]),
            ({"offset": 1, "limit": 2}, ids[1:]),
            ({"offset": 2, "limit": 2}, ids[2:]),
            ({"offset": 3, "limit": 2}, []),
        ):
            response = await client.get("/applications", headers=headers, params=params)
            assert response.status_code == 200
            assert [row["id"] for row in response.json()] == expected


async def test_users_can_only_read_their_own_application(client, separate_applications):
    for headers, application_id in separate_applications:
        response = await client.get(f"/applications/{application_id}", headers=headers)
        assert response.status_code == 200
        assert response.json()["id"] == application_id

    (first_headers, _), (_, second_id) = separate_applications
    response = await client.get(f"/applications/{second_id}", headers=first_headers)
    assert response.status_code == 404


async def test_users_can_only_delete_their_own_application(client, separate_applications):
    (first_headers, first_id), (second_headers, second_id) = separate_applications
    response = await client.delete(f"/applications/{second_id}", headers=first_headers)
    assert response.status_code == 404

    for headers, application_id in separate_applications:
        response = await client.get(f"/applications/{application_id}", headers=headers)
        assert response.status_code == 200
        assert response.json()["id"] == application_id

    response = await client.delete(f"/applications/{first_id}", headers=first_headers)
    assert response.status_code == 200
    response = await client.get(f"/applications/{first_id}", headers=first_headers)
    assert response.status_code == 404
    response = await client.get(f"/applications/{second_id}", headers=second_headers)
    assert response.status_code == 200


async def test_owner_can_update_status(client, separate_applications):
    (headers, application_id), _ = separate_applications
    path = f"/applications/{application_id}"
    response = await client.patch(path, params={"status": "interview"}, headers=headers)
    assert response.status_code == 200
    assert (await client.get(path, headers=headers)).json()["status"] == "interview"


async def test_other_user_cannot_update_status(client, separate_applications):
    (other, _), (owner, application_id) = separate_applications
    path = f"/applications/{application_id}"
    response = await client.patch(path, params={"status": "offer"}, headers=other)
    assert (await client.get(path, headers=owner)).json()["status"] == "applied"
    assert response.status_code == 404


async def test_status_update_requires_login(client, separate_applications):
    (owner, application_id), _ = separate_applications
    path = f"/applications/{application_id}"
    response = await client.patch(path, params={"status": "offer"})
    assert response.status_code == 401
    assert (await client.get(path, headers=owner)).json()["status"] == "applied"


async def test_invalid_status_is_rejected(client, separate_applications):
    (owner, application_id), _ = separate_applications
    path = f"/applications/{application_id}"
    response = await client.patch(path, params={"status": "invalid"}, headers=owner)
    assert response.status_code == 422
    assert (await client.get(path, headers=owner)).json()["status"] == "applied"
