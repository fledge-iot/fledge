
# -*- coding: utf-8 -*-

# FLEDGE_BEGIN
# See: http://fledge-iot.readthedocs.io/
# FLEDGE_END

""" Test fledge/common/web/middleware.py """

from aiohttp import web
import pytest
import json

from fledge.common.web import middleware
from fledge.services.core import routes

__copyright__ = "Copyright (c) 2017 OSIsoft, LLC"
__license__ = "Apache 2.0"
__version__ = "${VERSION}"


class TestMiddleware:

    @pytest.fixture
    def client(self, loop, aiohttp_server, aiohttp_client):
        async def handler0(request):
            raise RuntimeError('Error text')

        async def handler1(request):
            raise web.HTTPConflict(reason="foo", text='{"key": "conflict"}')

        async def handler2(request):
            raise web.HTTPNotFound(text='{"key": "not found"}')

        async def handler4(request):
            return web.json_response({"key": "Okay"})

        app = web.Application(loop=loop, middlewares=[middleware.error_middleware])
        # fill the routes table
        routes.setup(app)
        app.router.add_route('GET', '/test', handler0)
        app.router.add_route('GET', '/test-web-ex1', handler1)
        app.router.add_route('GET', '/test-web-ex2', handler2)
        app.router.add_route('GET', '/test-okay', handler4)

        server = loop.run_until_complete(aiohttp_server(app))
        loop.run_until_complete(server.start_server(loop=loop))
        client = loop.run_until_complete(aiohttp_client(server))
        return client

    async def test_middleware_for_unhandled_exception(self, client):
        resp = await client.get('/test')

        assert 500 == resp.status
        txt = await resp.text()
        assert {"error": {"message": "[RuntimeError] Error text"}} == json.loads(txt)

    async def test_middleware_allows_exception_trace(self, client):
        resp = await client.get('/test?trace=1')

        assert 500 == resp.status
        txt = await resp.text()
        res_dict = json.loads(txt)
        assert '[RuntimeError] Error text' == res_dict["error"]["message"]
        # 2 additional key value pairs
        assert 'RuntimeError' == res_dict["error"]["exception"]
        assert 'RuntimeError' in res_dict["error"]["traceback"]

    async def test_http_exception(self, client):
        resp = await client.get('/test-web-ex1')

        assert 409 == resp.status
        assert "foo" == resp.reason
        txt = await resp.text()
        assert {'key': 'conflict'} == json.loads(txt)

    async def test_no_trace_for_http_exception(self, client):
        resp = await client.get('/test-web-ex1?trace=1')

        assert 409 == resp.status
        assert "foo" == resp.reason
        txt = await resp.text()
        assert {'key': 'conflict'} == json.loads(txt)

    async def test_another_http_exception(self, client):
        resp = await client.get('/test-web-ex2')

        assert 404 == resp.status
        assert "Not Found" == resp.reason
        txt = await resp.text()
        assert {'key': 'not found'} == json.loads(txt)

    async def test_http_ok(self, client):
        resp = await client.get('/test-okay')

        assert 200 == resp.status
        assert "OK" == resp.reason
        txt = await resp.text()
        assert {'key': 'Okay'} == json.loads(txt)


class TestValidateRequests:

    @staticmethod
    def _request(method, url, role_id, user_id=7):
        from unittest.mock import MagicMock
        from yarl import URL
        req = MagicMock()
        req.method = method
        req.rel_url = URL(url)
        req.path = req.rel_url.path
        req.query = req.rel_url.query
        req.query_string = req.rel_url.query_string
        req.user = {"id": user_id, "role_id": role_id}
        req.user_is_admin = role_id == 1
        return req

    @pytest.mark.parametrize("method, url", [
        ("POST", "/fledge/service"),
        ("PUT", "/fledge/service/collector/type/update"),
        ("DELETE", "/fledge/service/collector"),
    ])
    @pytest.mark.parametrize("role_id", [3, 4])
    async def test_restricted_write_rejected(self, method, url, role_id):
        with pytest.raises(web.HTTPForbidden):
            await middleware.validate_requests(self._request(method, url, role_id))

    @pytest.mark.parametrize("method, url, role_id", [
        ("PUT", "/fledge/logout", 3), ("PUT", "/fledge/9/logout", 3),
        ("PUT", "/fledge/logout?trace=1", 3),
        ("PUT", "/fledge/user", 3), ("PUT", "/fledge/user/7/password", 3),
        ("PUT", "/fledge/plugin/validate", 3), ("PUT", "/fledge/extension/bucket/match", 3),
        ("PUT", "/fledge/logout", 4), ("PUT", "/fledge/9/logout", 4),
        ("PUT", "/fledge/logout?trace=1", 4),
        ("PUT", "/fledge/user", 4), ("PUT", "/fledge/user/7/password", 4),
    ])
    async def test_self_service_write_allowed(self, method, url, role_id):
        await middleware.validate_requests(self._request(method, url, role_id))

    async def test_viewer_cannot_change_other_users_password(self):
        with pytest.raises(web.HTTPForbidden):
            await middleware.validate_requests(self._request("PUT", "/fledge/user/8/password", 3))

    @pytest.mark.parametrize("url", [
        "/fledge/service/foo/debug?action=buffer",
        "/fledge/service/foo/debug?action=",
    ])
    async def test_viewer_debug_action_rejected(self, url):
        with pytest.raises(web.HTTPForbidden):
            await middleware.validate_requests(self._request("GET", url, 3))

    async def test_viewer_reads_allowed(self):
        await middleware.validate_requests(self._request("GET", "/fledge/service", 3))

    @pytest.mark.parametrize("url", [
        "/fledge/category",
        "/fledge/service/info",
    ])
    async def test_data_viewer_restricted_read_rejected(self, url):
        with pytest.raises(web.HTTPForbidden):
            await middleware.validate_requests(self._request("GET", url, 4))

    @pytest.mark.parametrize("url", [
        "/fledge/ping", "/fledge/asset", "/fledge/statistics", "/fledge/service",
        "/fledge/user?id=4", "/fledge/user/role", "/fledge/service?limit=1",
    ])
    async def test_data_viewer_reads_allowed(self, url):
        await middleware.validate_requests(self._request("GET", url, 4))


class TestEncodedPathsAndUserListing:

    @staticmethod
    def _request(method, url, role_id):
        from unittest.mock import MagicMock
        from yarl import URL
        req = MagicMock()
        req.method = method
        req.rel_url = URL(url)
        req.path = req.rel_url.path
        req.query = req.rel_url.query
        req.query_string = req.rel_url.query_string
        req.user = {"id": 7, "role_id": role_id}
        req.user_is_admin = role_id == 1
        return req

    @pytest.mark.parametrize("url", [
        "/fledge/control/script", "/fledge/%63ontrol/script", "/fledge/control%2Fscript",
        "/fledge/%63ontrol/pipeline/1",
    ])
    @pytest.mark.parametrize("method", ["POST", "PUT", "DELETE"])
    async def test_editor_control_restriction_applies_to_encoded_paths(self, method, url):
        with pytest.raises(web.HTTPForbidden):
            await middleware.validate_requests(self._request(method, url, 2))

    @pytest.mark.parametrize("url", ["/fledge/control/request/ep", "/fledge/%63ontrol/request/ep"])
    async def test_editor_control_request_allowed(self, url):
        await middleware.validate_requests(self._request("PUT", url, 2))

    @pytest.mark.parametrize("role_id", [2, 3, 4])
    @pytest.mark.parametrize("url", [
        "/fledge/user", "/fledge/user?x=1", "/fledge/user?id=", "/fledge/user?username=",
        "/fledge/user?id=&username=", "/fledge/user?trace=1",
    ])
    async def test_user_listing_rejected(self, role_id, url):
        with pytest.raises(web.HTTPForbidden):
            await middleware.validate_requests(self._request("GET", url, role_id))

    @pytest.mark.parametrize("role_id", [2, 3, 4])
    @pytest.mark.parametrize("url", ["/fledge/user?id=7", "/fledge/user?username=viewer", "/fledge/user?id=7&x=1"])
    async def test_own_user_lookup_passes_middleware(self, role_id, url):
        await middleware.validate_requests(self._request("GET", url, role_id))

    @pytest.mark.parametrize("role_id", [1, 5])
    @pytest.mark.parametrize("url", ["/fledge/user", "/fledge/user?x=1"])
    async def test_admin_and_control_can_list_users(self, role_id, url):
        await middleware.validate_requests(self._request("GET", url, role_id))
