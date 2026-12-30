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
