"""Faza 3 testləri — qeydiyyat, auth, kredit, iş həyat dövrü."""
import uuid

from fastapi.testclient import TestClient

from api.app import app

STORY = "Balaca tülkü Nara ulduz axtarır. Nara meşədə qaçdı. Ulduzu tapdı."


def _client():
    return TestClient(app)


def _signup(c, code="BETA2027"):
    r = c.post("/users", json={"email": f"{uuid.uuid4().hex[:6]}@t.az", "invite_code": code})
    return r


def test_signup_requires_invite_code():
    with _client() as c:
        assert _signup(c, code="WRONG").status_code == 403
        r = _signup(c)
        assert r.status_code == 201 and r.json()["api_key"].startswith("vga_")


def test_auth_rejects_missing_key():
    with _client() as c:
        assert c.get("/me").status_code == 401


def test_job_lifecycle_charges_credits_and_returns_video():
    with _client() as c:
        key = _signup(c).json()["api_key"]
        h = {"X-API-Key": key}
        est = c.post("/estimate", json={"channel_id": "kids_tales", "prompt": STORY}, headers=h).json()

        job = c.post("/jobs", json={"channel_id": "kids_tales", "prompt": STORY}, headers=h).json()
        status = c.get(f"/jobs/{job['job_id']}", headers=h).json()
        assert status["status"] == "done", status
        assert status["cost"] == est["cost"]
        assert c.get("/me", headers=h).json()["credits"] == 20 - est["cost"]

        video = c.get(f"/jobs/{job['job_id']}/video", headers=h)
        assert video.status_code == 200 and video.headers["content-type"] == "video/mp4"


def test_insufficient_credits_fails_without_charge():
    with _client() as c:
        key = _signup(c).json()["api_key"]
        h = {"X-API-Key": key}
        long_story = " ".join(f"Nara {i}-ci dəfə qaçdı və sıçradı." for i in range(30))
        job = c.post("/jobs", json={"channel_id": "kids_tales", "prompt": long_story}, headers=h).json()
        status = c.get(f"/jobs/{job['job_id']}", headers=h).json()
        assert status["status"] == "failed" and "kredit" in status["error"]
        assert c.get("/me", headers=h).json()["credits"] == 20


def test_users_cannot_see_each_others_jobs():
    with _client() as c:
        a = {"X-API-Key": _signup(c).json()["api_key"]}
        b = {"X-API-Key": _signup(c).json()["api_key"]}
        job = c.post("/jobs", json={"channel_id": "kids_tales", "prompt": STORY}, headers=a).json()
        assert c.get(f"/jobs/{job['job_id']}", headers=b).status_code == 404
