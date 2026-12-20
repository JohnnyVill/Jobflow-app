from datetime import UTC, datetime, timedelta

import jwt
import pytest
from sqlalchemy import select
from sqlalchemy.orm import undefer

from app.core.security import key, token_algorithm
from app.db.models.application import Application
from app.db.models.user import User
from app.tests.conftest import async_test_session_local


#Data used to every application test
@pytest.fixture
def sample_applications():
    return [
        {
            "company": "google",
            "position": "software engineer",
            "status": "offer"
        },
        {

            "company": "amazon",
            "position": "backend engineer",
            "status": "applied"
        },
        {
            "company": "microsoft",
            "position": "software engineer",
            "status": "interview"
        }
    ]

#Data used for every user test
@pytest.fixture
def sample_users():
    return [
        {
            "email": "joe@gmail.com",
            "password": "softwareengineer",
        },
        {

            "email": "doe@yahoo.com",
            "password": "backendengineer",
        },
        {
            "email": "jane@gmail.com",
            "password": "frontendengineer",
        }
    ]



async def test_registration(client, sample_users):
    plaintext_password = "softwareengineer"
    for user in sample_users:
        response = await client.post(
            "/auth/register",
            json=user
        )
        assert response.status_code == 200
        data = response.json()

        assert "password" not in data
        assert "password_hash" not in data
    
    async with async_test_session_local() as db:
        result = await db.execute(
            select(User)
            .options(undefer(User.password_hash))
            .where(User.email == "joe@gmail.com")
        )
        stored_user = result.scalar_one()

        assert stored_user.password_hash != plaintext_password
        assert stored_user.check_password(plaintext_password) is True
        assert stored_user.check_password("wrong_password") is False

async def test_login(client, sample_users):
    for user in sample_users:
        response = await client.post(
            "/auth/register",
            json=user
        )
        assert response.status_code == 200
    user_login = {
        "email": "joe@gmail.com",
        "password": "softwareengineer",
    }
    login = await client.post(
        "/auth/login",
        json=user_login
    )
    assert login.status_code == 200
    data = login.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str)
    assert len(data["access_token"]) > 0

async def test_incorrect_login(client, sample_users):
    for user in sample_users:
        response = await client.post(
            "/auth/register",
            json=user
        )
        assert response.status_code == 200
    user_login = {
        "email": "joe@gmail.com",
        "password": "softengineer",
    }
    login = await client.post(
        "/auth/login",
        json=user_login
    )
    assert login.status_code == 401
    assert login.json()["detail"] == "Invalid email or password"
    

async def test_nonuser_login(client, sample_users):
    for user in sample_users:
        response = await client.post(
            "/auth/register",
            json=user
        )
        assert response.status_code == 200
    user_login = {
        "email": "jill@gmail.com",
        "password": "softwareengineer",
    }
    login = await client.post(
        "/auth/login",
        json=user_login
    )
    assert login.status_code == 401
    data = login.json()
    assert data == {
        "detail": "Invalid email or password"
    }

async def test_missing_token(client):
    response = await client.get("/users/me")

    assert response.status_code == 401

async def test_malformed_token(client):
    response = await client.get(
        "/users/me",
        headers={
            "Authorization": "Bearer this-is-not-a-valid-token"
        }
    )

    assert response.status_code == 401

async def test_get_user(client, sample_users):
    for user in sample_users:
        response = await client.post(
            "/auth/register",
            json=user
        )
        assert response.status_code == 200
    user_login = {
        "email": "joe@gmail.com",
        "password": "softwareengineer",
    }
    login = await client.post(
        "/auth/login",
        json=user_login
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    response = await client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )
    data = response.json()

    assert data["email"] == "joe@gmail.com"
    assert "password_hash" not in data
    assert "password" not in data


async def test_expired_token(client):
    expired_payload = {
        "sub": "1",
        "exp": datetime.now(UTC) - timedelta(minutes=1)
    }

    expired_token = jwt.encode(
        expired_payload,
        key,
        algorithm=token_algorithm
    )

    response = await client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401


async def test_unknown_subject(client):
    payload = {
        "sub": "99999",
        "exp": datetime.now(UTC) + timedelta(minutes=30)
    }

    token = jwt.encode(
        payload,
        key,
        algorithm=token_algorithm
    )

    response = await client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401

    
async def test_duplicate_email(client, sample_users):
    for user in sample_users:
        response = await client.post(
            "/auth/register",
            json=user
        )
        assert response.status_code == 200

    #test duplicate

    duplicate = await client.post(
        "/auth/register",
        json= {
        
            "email": "doe@yahoo.com",
            "password": "backendengineer",
        }
    )
    assert duplicate.status_code == 409
    
async def test_post_applications(client, sample_applications, auth_headers):        
    for application in sample_applications:
        response = await client.post(
            "/applications",
            json=application,
            headers=auth_headers
        )
        assert response.status_code == 200


@pytest.mark.parametrize("listing, employer", [
    ("https://jobs.example.com/123", "https://company.example.com/apply/123"),
    ("https://jobs.example.com/123", None),
    (None, "https://company.example.com/apply/123"),
    (None, None),
])
async def test_application_links(client, auth_headers, listing, employer):
    payload = {"company": "Example", "position": "Engineer", "status": "applied",
               "applied_date": "2025-03-01"}
    if listing:
        payload["job_listing_url"] = listing
    if employer:
        payload["employer_application_url"] = employer
    response = await client.post("/applications", json=payload, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["job_listing_url"] == listing
    assert data["employer_application_url"] == employer
    assert data["source"] == "Unknown"
    assert data["applied_date"] == payload["applied_date"]


@pytest.mark.parametrize("include_applied_date", [True, False])
async def test_application_without_known_applied_date(client, auth_headers, include_applied_date):
    payload = {"company": "Example", "position": "Engineer", "status": "applied"}
    if include_applied_date:
        payload["applied_date"] = None

    response = await client.post("/applications", json=payload, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["applied_date"] is None


async def test_duplicate_application(client, sample_applications,auth_headers):
    #populate table with data
    for application in sample_applications:
        response = await client.post(
            "/applications",
            json=application,
            headers=auth_headers
        )
        assert response.status_code == 200


    #test            
    response = await client.post(
        "/applications",
        json = {
            "company": "amazon",
            "position": "backend engineer",
            "status": "applied"      
        },
        headers=auth_headers
    )

    assert response.status_code == 409

async def test_get_applications(client, sample_applications, auth_headers):
    #populate table with data
    for application in sample_applications:
        response = await client.post(
            "/applications",
            json=application,
            headers=auth_headers
        )
        assert response.status_code == 200    
    response = await client.get("/applications",headers=auth_headers)


    #test
    assert response.status_code == 200
    data = response.json()
    assert len(data) == len(sample_applications)

async def test_get_applications_pagination(client, auth_headers):
    application_ids = []
    for index in range(21):
        response = await client.post(
            "/applications",
            json={"company": f"Company {index}", "position": "Engineer", "status": "applied"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        application_ids.append(response.json()["id"])

    for params, expected_ids in (
        ({}, application_ids[:20]),
        ({"offset": 20}, application_ids[20:]),
        ({"offset": 1, "limit": 2}, application_ids[1:3]),
        ({"offset": 21}, []),
    ):
        response = await client.get("/applications", params=params, headers=auth_headers)
        assert response.status_code == 200
        assert [application["id"] for application in response.json()] == expected_ids


@pytest.mark.parametrize("params", [{"offset": -1}, {"limit": 0}, {"limit": 21}, {"limit": "abc"}])
async def test_get_applications_rejects_invalid_pagination(client, auth_headers, params):
    response = await client.get("/applications", params=params, headers=auth_headers)
    assert response.status_code == 422


async def test_get_application_id(client, sample_applications,auth_headers):
    #populate table with data
    for application in sample_applications:
        response = await client.post(
            "/applications",
            json=application,
            headers=auth_headers
        )
        assert response.status_code == 200

    #test
    get_id = await client.get("applications",headers=auth_headers)
    data_id = get_id.json()

    response = await client.get(f"/applications/{data_id[0]["id"]}",headers=auth_headers)


    assert response.status_code == 200
    data = response.json()
    assert data["company"] == data_id[0]["company"]
    assert data["status"] == data_id[0]["status"]

async def test_delete_application(client, sample_applications,auth_headers):
    #populate table with data
    for application in sample_applications:
        response = await client.post(
            "/applications",
            json=application,
            headers=auth_headers
        )
        assert response.status_code == 200


    #test
    get_id = await client.get("applications",headers=auth_headers)
    data_id = get_id.json()

    response = await client.delete(f"/applications/{data_id[0]["id"]}", headers=auth_headers)
    delete = await client.get("applications", headers=auth_headers)

    post_delete = delete.json()
    assert response.status_code == 200

    assert len(post_delete) == len(sample_applications) - 1
    assert all(
        application["id"] != data_id[0]["id"]
        for application in post_delete
    )
    


async def test_get_missing_application(client, auth_headers):
    response = await client.get("/applications/999", headers=auth_headers)

    assert response.status_code == 404


async def test_delete_nonexisting_application(client, auth_headers):
    response = await client.delete("/applications/999", headers=auth_headers)
    assert response.status_code == 404


async def test_invalid_application(client, auth_headers):
    response = await client.post(
        "/applications",
        json={
            "company":"good vibes",
            "position":"vibe cordinator",
            "status":"lost"
        },
        headers=auth_headers
    )

    assert response.status_code ==  422

@pytest.mark.parametrize(
    "method,url",
    [
        ("post", "/applications"),
        ("get", "/applications"),
        ("get", "/applications/1"),
        ("delete", "/applications/1"),
    ]
)
async def test_application_routes_require_authentication(
    client,
    method,
    url
):
    request = getattr(client, method)

    kwargs = {}

    if method == "post":
        kwargs["json"] = {
            "company": "google",
            "position": "engineer",
            "status": "applied",
        }

    response = await request(url, **kwargs)

    assert response.status_code == 401


@pytest.mark.parametrize(
    "method,url",
    [
        ("post", "/applications"),
        ("get", "/applications"),
        ("get", "/applications/1"),
        ("delete", "/applications/1"),
    ]
)
async def test_application_routes_reject_invalid_token(
    client,
    method,
    url
):
    request = getattr(client, method)

    kwargs = {
        "headers": {
            "Authorization": "Bearer invalid-token"
        }
    }

    if method == "post":
        kwargs["json"] = {
            "company": "google",
            "position": "engineer",
            "status": "applied",
        }

    response = await request(url, **kwargs)

    assert response.status_code == 401

async def test_application_assigned_to_current_user(
    client,
    auth_headers,
):
    response = await client.post(
        "/applications",
        json={
            "company": "Visa",
            "position": "Software Engineer",
            "status": "applied",
        },
        headers=auth_headers,
    )
    expected_user_id = 1
    assert response.status_code == 200

    application_id = response.json()["id"]

    async with async_test_session_local() as db:
        result = await db.execute(
            select(Application)
            .where(Application.id == application_id)
        )
        application = result.scalar_one()

        # Compare this against the authenticated user's id
        assert application.user_id == expected_user_id


async def test_duplicate_application_is_per_user(client, auth_headers):
    application = {
        "company": "Visa",
        "position": "Software Engineer",
        "status": "applied",
    }

    # register/login User A
    # headers_a = ...
    headers_a = auth_headers
    first = await client.post(
        "/applications",
        json=application,
        headers=headers_a,
    )
    assert first.status_code == 200

    duplicate = await client.post(
        "/applications",
        json=application,
        headers=headers_a,
    )
    assert duplicate.status_code == 409

    # register/login User B
    # headers_b = ...
      # User B
    user_b = {
        "email": "userb@example.com",
        "password": "password123",
    }

    register = await client.post(
        "/auth/register",
        json=user_b,
    )
    assert register.status_code == 200

    login = await client.post(
        "/auth/login",
        json=user_b,
    )
    assert login.status_code == 200

    token_b = login.json()["access_token"]

    headers_b = {
        "Authorization": f"Bearer {token_b}"
    }

    other_user = await client.post(
        "/applications",
        json=application,
        headers=headers_b,
    )
    assert other_user.status_code == 200

    for headers, owned_application in ((headers_a, first), (headers_b, other_user)):
        response = await client.get("/applications", params={"limit": 1}, headers=headers)
        assert response.status_code == 200
        assert [item["id"] for item in response.json()] == [owned_application.json()["id"]]
