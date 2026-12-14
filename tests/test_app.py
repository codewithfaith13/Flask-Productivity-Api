def signup(client, username="faith", password="password123"):
    return client.post("/signup", json={"username": username, "password": password})


def test_signup_login_logout_check_session(client):
    assert signup(client).status_code == 201
    assert client.get("/check_session").status_code == 200
    assert client.delete("/logout").status_code == 204
    assert client.get("/check_session").status_code == 401
    assert client.post("/login", json={"username": "faith", "password": "wrong"}).status_code == 401
    assert client.post("/login", json={"username": "faith", "password": "password123"}).status_code == 200


def test_duplicate_username_rejected(client):
    signup(client)
    assert signup(client).status_code == 422


def test_notes_need_login(client):
    assert client.get("/notes").status_code == 401
    assert client.post("/notes", json={"title": "a", "content": "b"}).status_code == 401


def test_crud_and_pagination(client):
    signup(client)
    for i in range(7):
        r = client.post("/notes", json={"title": f"Note {i}", "content": "text"})
        assert r.status_code == 201
    page2 = client.get("/notes?page=2&per_page=5").get_json()
    assert page2["total"] == 7 and len(page2["notes"]) == 2 and page2["total_pages"] == 2

    note_id = page2["notes"][0]["id"]
    assert client.patch(f"/notes/{note_id}", json={"title": "New"}).get_json()["title"] == "New"
    assert client.delete(f"/notes/{note_id}").status_code == 204
    assert client.get(f"/notes/{note_id}").status_code == 404


def test_cannot_touch_other_users_notes(client):
    signup(client, "faith")
    note_id = client.post("/notes", json={"title": "mine", "content": "secret"}).get_json()["id"]
    client.delete("/logout")

    signup(client, "rose")
    assert client.get("/notes").get_json()["total"] == 0
    assert client.get(f"/notes/{note_id}").status_code == 403
    assert client.patch(f"/notes/{note_id}", json={"title": "hacked"}).status_code == 403
    assert client.delete(f"/notes/{note_id}").status_code == 403
