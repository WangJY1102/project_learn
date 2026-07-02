#!/usr/bin/env python
# -*- coding: utf-8 -*-
import pytest
import sqlalchemy.exc

from tests.helpers import (
    create_ctfd,
    destroy_ctfd,
    gen_challenge,
    gen_tag,
    login_as_user,
)

@pytest.fixture
def app():
    """每个测试自动获得一个 clean 的应用实例"""
    _app = create_ctfd()
    yield _app # yield = 把 app 交给测试函数，测试结束后回到这里
    destroy_ctfd(_app)

@pytest.mark.parametrize("method, url, kwargs", [ # 声明三个变量名
    ("get", "/api/v1/tags", {"json": ""}),
    ("post", "/api/v1/tags", {}),
    ("get", "/api/v1/tags/1", {"json": ""}),
    ("patch", "/api/v1/tags/1", {}),
    ("delete", "/api/v1/tags/1", {})
])
def test_api_tags_get_non_admin(app, method, url, kwargs): # 参数名和变量名一一对应
    """Can a user get /api/v1/tags if not admin"""

    with app.app_context():
        gen_challenge(app.db)
        gen_tag(app.db, 1)
        with app.test_client() as client:
            # getattr(client, method) 把字符串 "get" 变成 client.get，**kwargs 把字典展开成关键字参数。
            r = getattr(client, method)(url, **kwargs)
            assert r.status_code == 403

    # with app.app_context():
    #     gen_challenge(app.db)
    #     gen_tag(app.db, 1)
    #     with app.test_client() as client:
    #         r = client.get("/api/v1/tags", json="")
    #         assert r.status_code == 403

    #         # test_api_tags_post_non_admin
    #         """Can a user post /api/v1/tags if not admin"""
    #         r = client.post("/api/v1/tags")
    #         assert r.status_code == 403

    #         # test_api_tag_get_non_admin
    #         """Can a user get /api/v1/tags/<tag_id> if not admin"""
    #         r = client.get("/api/v1/tags/1", json="")
    #         assert r.status_code == 403

    #         # test_api_tag_patch_non_admin
    #         """Can a user patch /api/v1/tags/<tag_id> if not admin"""
    #         r = client.patch("/api/v1/tags/1", json="")
    #         assert r.status_code == 403

    #         # test_api_tag_delete_non_admin
    #         """Can a user delete /api/v1/tags/<tag_id> if not admin"""
    #         r = client.delete("/api/v1/tags/1", json="")
    #         assert r.status_code == 403



def test_api_tags_get_admin(app):
    """Can a user get /api/v1/tags if admin"""
    with app.app_context():
        with login_as_user(app, "admin") as client:
            r = client.get("/api/v1/tags", json="")
            assert r.status_code == 200


def test_api_tags_post_admin(app):
    """Can a user post /api/v1/tags if admin"""

    with app.app_context():
        gen_challenge(app.db)
        with login_as_user(app, name="admin") as client:
            r = client.post("/api/v1/tags", json={"value": "tag", "challenge": 1})
            assert r.status_code == 200



def test_api_tag_get_admin(app):
    """Can a user get /api/v1/tags/<tag_id> if admin"""

    with app.app_context():
        gen_challenge(app.db)
        gen_tag(app.db, 1)
        with login_as_user(app, "admin") as client:
            r = client.get("/api/v1/tags/1", json="")
            assert r.status_code == 200



def test_api_tag_patch_admin(app):
    """Can a user patch /api/v1/tags/<tag_id> if admin"""

    with app.app_context():
        gen_challenge(app.db)
        gen_tag(app.db, 1)
        with login_as_user(app, "admin") as client:
            r = client.patch(
                "/api/v1/tags/1", json={"value": "tag_edit", "challenge_id": 1}
            )
            assert r.status_code == 200
            assert r.get_json()["data"]["value"] == "tag_edit"



def test_api_tag_delete_admin(app):
    """Can a user delete /api/v1/tags/<tag_id> if admin"""

    with app.app_context():
        gen_challenge(app.db)
        gen_tag(app.db, 1)
        with login_as_user(app, "admin") as client:
            r = client.delete("/api/v1/tags/1", json="")
            assert r.status_code == 200
            assert r.get_json().get("data") is None


@pytest.mark.xfail(raises=sqlalchemy.exc.IntegrityError, reason="Bug: negative challenge_id causes IntegrityError (500) instead of 400")
def test_api_tags_post_negative_challenge_id():
    """POST /api/v1/tags with negative challenge_id should return 400"""
    app = create_ctfd()
    with app.app_context():
        gen_challenge(app.db)
        with login_as_user(app, "admin") as client:
            r = client.post("/api/v1/tags", json={"value": "test_tag", "challenge_id": -6})
            assert r.status_code == 400
    destroy_ctfd(app)


