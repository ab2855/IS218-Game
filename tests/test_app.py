"""Actual HTTP/database checks with CSRF enabled and synthetic users."""
import re
from concurrent.futures import ThreadPoolExecutor
import pytest

from panictype import create_app
from panictype.rules import PASSAGES, score, triggers, every_error, cooldown_error, conditional_triggers

PASSWORD = "synthetic-test-password"
NEW_PASSWORD = "different-test-password"


@pytest.fixture
def app(tmp_path):
    clock = [1000000.0]
    instance = create_app({
        "TESTING": True, "SECRET_KEY": "synthetic-test-key-not-for-runtime",
        "DATABASE": str(tmp_path / "test.sqlite"), "NOW": lambda: clock[0],
    })
    instance.clock = clock
    return instance


def token(client, path="/login"):
    response = client.get(path)
    match = re.search(r'name="csrf-token" content="([^"]+)"', response.text)
    assert match, response.text
    return match.group(1)


def register(client, name="alice"):
    return client.post("/register", data={
        "csrf_token": token(client, "/register"), "username": name,
        "display_name": name.title(), "password": PASSWORD,
    })


def login(client, name="alice", password=PASSWORD):
    return client.post("/login", data={
        "csrf_token": token(client), "username": name, "password": password,
    })


def post_json(client, path, data):
    return client.post(path, json=data, headers={"X-CSRFToken": token(client, "/race")})


def start(client):
    response = post_json(client, "/api/races", {"passage_id": "hallway"})
    assert response.status_code == 201
    return response.json["id"]


def events():
    return [{"type": "insert", "char": char} for char in PASSAGES["hallway"]]


def finish(app, client, race_id):
    app.clock[0] += 60
    return post_json(client, f"/api/races/{race_id}/finish", {"events": events()})


def prepared(app):
    client = app.test_client()
    assert register(client).status_code == 302
    assert login(client).status_code == 302
    return client


def test_complete_journey_save_history_and_signout(app):
    client = prepared(app)
    assert "Your first finish is waiting." in client.get("/dashboard").text
    race_id = start(client)
    response = finish(app, client, race_id)
    assert response.status_code == 201
    result = client.get(response.json["url"])
    assert result.status_code == 200
    assert "RESULT SAVED TO YOUR ACCOUNT" in result.text
    assert "Hallway" in client.get("/dashboard").text
    assert client.get("/race").status_code == 200
    response = client.post("/logout", data={"csrf_token": token(client, "/dashboard")})
    assert response.status_code == 302
    assert client.get("/dashboard").status_code == 302


def test_wrong_password_and_duplicate_username(app):
    client = app.test_client()
    register(client)
    assert register(client).status_code == 409
    response = login(client, password="incorrect-password")
    assert response.status_code == 401
    assert "Incorrect username or password" in response.text
    assert client.get("/dashboard").status_code == 302


def test_second_user_cannot_read_finish_or_cancel_others_race(app):
    alice = prepared(app)
    race_id = start(alice)
    bob = app.test_client()
    register(bob, "bob")
    login(bob, "bob")
    assert post_json(bob, f"/api/races/{race_id}/finish", {"events": events()}).status_code == 404
    assert post_json(bob, f"/api/races/{race_id}/cancel", {}).status_code == 404
    finish(app, alice, race_id)
    assert bob.get(f"/results/{race_id}").status_code == 404
    assert "Hallway" not in bob.get("/dashboard").text
    assert alice.get(f"/results/{race_id}").status_code == 200


def test_expired_session_rejected_for_private_page_and_save(app):
    client = prepared(app)
    race_id = start(client)
    api_token = token(client, "/race")
    app.clock[0] += 1801
    assert client.get("/dashboard").status_code == 302
    response = client.post(f"/api/races/{race_id}/finish", json={"events": events()},
                           headers={"X-CSRFToken": api_token})
    assert response.status_code == 401
    with app.app_context():
        assert app.db().execute("SELECT status FROM races WHERE id=?", (race_id,)).fetchone()[0] == "started"


def test_repeated_save_returns_same_result_and_one_row(app):
    client = prepared(app)
    race_id = start(client)
    first = finish(app, client, race_id)
    second = post_json(client, f"/api/races/{race_id}/finish", {"events": events()})
    assert first.status_code == 201
    assert second.status_code == 200 and second.json["duplicate"] is True
    assert first.json["url"] == second.json["url"]
    with app.app_context():
        assert app.db().execute("SELECT COUNT(*) FROM races WHERE status='completed'").fetchone()[0] == 1


def test_concurrent_duplicate_completions_save_once(app):
    client = prepared(app)
    race_id = start(client)
    cookie = client.get_cookie("session").value
    csrf = token(client, "/race")
    # Read cookie after token generation (CSRF/session data must agree).
    cookie = client.get_cookie("session").value
    app.clock[0] += 60
    def submit():
        other = app.test_client()
        other.set_cookie("session", cookie)
        return other.post(f"/api/races/{race_id}/finish", json={"events": events()},
                          headers={"X-CSRFToken": csrf}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(lambda unused: submit(), range(2)))
    assert sorted(statuses) == [200, 201]
    with app.app_context():
        assert app.db().execute("SELECT COUNT(*) FROM races WHERE status='completed'").fetchone()[0] == 1


def test_persistence_after_app_restart_and_new_login(app):
    client = prepared(app)
    race_id = start(client)
    finish(app, client, race_id)
    restarted = create_app({
        "TESTING": True, "SECRET_KEY": app.config["SECRET_KEY"],
        "DATABASE": app.config["DATABASE"], "NOW": lambda: app.clock[0],
    })
    fresh = restarted.test_client()
    assert login(fresh).status_code == 302
    assert fresh.get(f"/results/{race_id}").status_code == 200
    assert "Hallway" in fresh.get("/dashboard").text


def test_display_name_preferences_persist_and_user_id_cannot_be_forged(app):
    alice = prepared(app)
    bob = app.test_client()
    register(bob, "bob")
    login(bob, "bob")
    response = alice.post("/account", data={
        "csrf_token": token(alice, "/account"), "action": "profile",
        "display_name": "New Alice", "scares": "on", "sound": "on", "user_id": "2",
    })
    assert response.status_code == 302
    assert "New Alice" in alice.get("/dashboard").text
    assert "Ready, Bob?" in bob.get("/dashboard").text
    with app.app_context():
        row = app.db().execute("SELECT * FROM users WHERE username='alice'").fetchone()
        assert row["scares"] == row["sound"] == 1


def test_wrong_current_password_then_password_change_revokes_all_sessions(app):
    first = prepared(app)
    second = app.test_client()
    login(second)
    stale_cookie = second.get_cookie("session").value
    wrong = first.post("/account", data={
        "csrf_token": token(first, "/account"), "action": "password",
        "current_password": "wrong", "new_password": NEW_PASSWORD,
    })
    assert wrong.status_code == 400
    assert "Current password is incorrect" in wrong.text
    response = first.post("/account", data={
        "csrf_token": token(first, "/account"), "action": "password",
        "current_password": PASSWORD, "new_password": NEW_PASSWORD,
    })
    assert response.status_code == 302
    second.set_cookie("session", stale_cookie)
    assert first.get("/dashboard").status_code == 302
    assert second.get("/dashboard").status_code == 302
    assert login(first).status_code == 401
    assert login(first, password=NEW_PASSWORD).status_code == 302


def test_logout_revokes_copied_cookie(app):
    client = prepared(app)
    old = client.get_cookie("session").value
    client.post("/logout", data={"csrf_token": token(client, "/dashboard")})
    replay = app.test_client()
    replay.set_cookie("session", old)
    assert replay.get("/dashboard").status_code == 302


def test_csrf_missing_invalid_and_signed_out_requests(app):
    client = prepared(app)
    assert client.post("/api/races", json={"passage_id": "hallway"}).status_code == 400
    assert client.post("/api/races", json={"passage_id": "hallway"},
                       headers={"X-CSRFToken": "invalid"}).status_code == 400
    visitor = app.test_client()
    assert visitor.post("/api/races", json={"passage_id": "hallway"},
                        headers={"X-CSRFToken": token(visitor)}).status_code == 401


def test_invalid_evidence_does_not_save_and_cancel_is_final(app):
    client = prepared(app)
    assert post_json(client, "/api/races", {"passage_id": "nonexistent"}).status_code == 400
    assert post_json(client, "/api/races", {"passage_id": ["hallway"]}).status_code == 400
    race_id = start(client)
    app.clock[0] += 10
    bad = post_json(client, f"/api/races/{race_id}/finish",
                    {"events": [{"type": "insert", "char": "x"}]})
    assert bad.status_code == 400
    post_json(client, f"/api/races/{race_id}/cancel", {})
    assert post_json(client, f"/api/races/{race_id}/finish", {"events": events()}).status_code == 409
    with app.app_context():
        assert app.db().execute("SELECT COUNT(*) FROM races WHERE status='completed'").fetchone()[0] == 0


def test_server_duration_overrides_forged_client_time_and_timeout(app):
    client = prepared(app)
    race_id = start(client)
    app.clock[0] += 60
    response = post_json(client, f"/api/races/{race_id}/finish",
                         {"events": events(), "elapsed_ms": 1, "wpm": 999999})
    assert response.status_code == 201
    with app.app_context():
        row = app.db().execute("SELECT * FROM races WHERE id=?", (race_id,)).fetchone()
        assert row["elapsed_ms"] == 60000
        assert row["wpm"] == round(len(PASSAGES["hallway"]) / 5, 2)
    late = start(client)
    app.clock[0] += 181
    assert post_json(client, f"/api/races/{late}/finish", {"events": events()}).status_code == 400


def test_password_is_hashed_and_display_name_is_escaped(app):
    client = prepared(app)
    with app.app_context():
        hashed = app.db().execute("SELECT password_hash FROM users").fetchone()[0]
        assert hashed != PASSWORD and hashed.startswith("scrypt:")
    client.post("/account", data={"csrf_token": token(client, "/account"),
                                 "action": "profile", "display_name": "<script>alert(1)</script>"})
    page = client.get("/dashboard").text
    assert "&lt;script&gt;" in page
    assert "<script>alert(1)</script>" not in page


def test_scoring_independent_fixture_and_deletion_history():
    history = [{"type": "insert", "char": "!"}, {"type": "delete"}] * 10
    history += [{"type": "insert", "char": "a"} for unused in range(250)]
    result = score("a" * 250, history, 60000)
    assert result["wpm"] == 50
    assert result["accuracy"] == 96.15
    assert result["mistakes"] == 10
    assert result["outcome"] == "win"


@pytest.mark.parametrize("duration,outcome", [(30000, "win"), (40000, "tie"), (50000, "loss")])
def test_pacer_outcomes(duration, outcome):
    result = score("a" * 100, [{"type": "insert", "char": "a"}] * 100, duration)
    assert result["outcome"] == outcome


@pytest.mark.parametrize("history,duration", [
    ([], 60000), ([{"type": "insert", "char": "ab"}], 1000),
    ([{"type": "delete"}], 1000), ([{"type": "paste", "char": "a"}], 1000),
    ([{"type": "insert", "char": "a"}], 0), ([{"type": "insert", "char": "a"}], 180001),
])
def test_invalid_rule_inputs(history, duration):
    with pytest.raises(ValueError):
        score("a", history, duration)


def test_strategy_comparison_and_reset():
    stamps = [0, 1000, 3500]
    assert triggers(stamps, every_error) == conditional_triggers(stamps, False) == stamps
    assert triggers(stamps, cooldown_error) == conditional_triggers(stamps, True) == [0, 3500]
    assert triggers([0], cooldown_error) == [0]


def test_guest_practice_needs_no_account_and_keeps_private_routes_protected(app):
    visitor = app.test_client()
    response = visitor.get("/guest")
    assert response.status_code == 200
    assert 'data-guest="true"' in response.text
    assert "Guest practice" in response.text
    assert "Play as Guest" in visitor.get("/login").text
    assert visitor.get("/race").status_code == 302
    assert visitor.get("/dashboard").status_code == 302
    assert visitor.get("/account").status_code == 302
    csrf = token(visitor, "/guest")
    rejected = visitor.post("/api/races", json={"passage_id": "hallway"},
                            headers={"X-CSRFToken": csrf})
    assert rejected.status_code == 401
    with app.app_context():
        assert app.db().execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
        assert app.db().execute("SELECT COUNT(*) FROM races").fetchone()[0] == 0


def test_supplied_images_use_webp_even_with_wrong_system_mapping(tmp_path, monkeypatch):
    import mimetypes
    mimetypes.init()
    monkeypatch.setitem(mimetypes.types_map, ".webp", "application/octet-stream")
    app = create_app({
        "TESTING": True, "SECRET_KEY": "image-test-only",
        "DATABASE": str(tmp_path / "images.sqlite"),
    })
    client = app.test_client()
    for number in range(1, 5):
        response = client.get(f"/static/images/campus-{number}.webp")
        assert response.status_code == 200
        assert response.mimetype == "image/webp"
        assert response.data[:4] == b"RIFF"
        assert response.data[8:12] == b"WEBP"
