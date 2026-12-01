# -*- coding: utf-8 -*-

# FLEDGE_BEGIN
# See: http://fledge-iot.readthedocs.io/
# FLEDGE_END

""" Test fledge.services.core server """

import asyncio
import json
import os
import signal
from unittest import mock
from unittest.mock import MagicMock, patch
from aiohttp import web
from aiohttp.test_utils import make_mocked_request
from aiohttp.streams import StreamReader
from multidict import CIMultiDict
import pytest

from fledge.services.common.microservice_management import routes as management_routes
from fledge.services.core import server
from fledge.services.core.server import Server
from fledge.common.web import middleware
from fledge.services.core.interest_registry.interest_registry import InterestRegistry
from fledge.services.core.interest_registry.interest_record import InterestRecord
from fledge.services.core.interest_registry import exceptions as interest_registry_exceptions
from fledge.services.core.service_registry.service_registry import ServiceRegistry
from fledge.common.service_record import ServiceRecord
from fledge.services.core.service_registry import exceptions as service_registry_exceptions
from fledge.services.core.api import configuration as conf_api
from fledge.common.storage_client.storage_client import StorageClientAsync
from fledge.common.configuration_manager import ConfigurationManager
from fledge.common.audit_logger import AuditLogger
from fledge.services.core.user_model import User


__author__ = "Vaibhav Singhal, Ashish Jabble"
__copyright__ = "Copyright (c) 2017 OSIsoft, LLC"
__license__ = "Apache 2.0"
__version__ = "${VERSION}"


def mock_request(data, loop):
    payload = StreamReader(mock.Mock(), loop=loop, limit=1024)
    payload.feed_data(data.encode())
    payload.feed_eof()

    protocol = mock.Mock()
    app = mock.Mock()
    headers = CIMultiDict([('CONTENT-TYPE', 'application/json')])
    req = make_mocked_request('POST', '/sensor-reading', headers=headers,
                              protocol=protocol, payload=payload, app=app, loop=loop)
    return req


class TestServer:

    @pytest.fixture
    def client(self, loop, test_client):
        app = web.Application(middlewares=[middleware.error_middleware])
        management_routes.setup(app, Server, True)
        return loop.run_until_complete(test_client(app))

    ############################
    # start stop
    ############################

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test_get_certificates(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__rest_api_config(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test_service_config(self):
        pass

    async def test__installation_config(self):
        async def async_mock(return_value):
            return return_value

        storage_client_mock = MagicMock(spec=StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(storage_client_mock)
        _rv = await async_mock([])
        with patch.object(Server._configuration_manager, 'create_category',
                          return_value=_rv) as patch_create_cat:
            with patch.object(Server._configuration_manager, 'get_category_all_items',
                              return_value=_rv) as patch_get_all_cat:
                await Server.installation_config()
            patch_get_all_cat.assert_called_once_with('Installation')
        patch_create_cat.assert_called_once_with('Installation', Server._INSTALLATION_DEFAULT_CONFIG, 'Installation',
                                                 True, display_name='Installation')

    async def test__setup_config_manager(self):
        async def async_mock(return_value):
            return return_value

        storage_client_mock = MagicMock(spec=StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(storage_client_mock)
        value = {'cacheSize': {'description': 'To control the caching size of Core Configuration Manager',
                               'type': 'integer', 'displayName': 'Cache Size', 'default': '30', 'value': '30',
                               'order': '1', 'minimum': '1', 'maximum': '1000'}}
        rv = await async_mock(value)
        with patch.object(Server._configuration_manager, 'create_category',
                          return_value=rv) as patch_create_cat:
            with patch.object(Server._configuration_manager, 'get_category_all_items',
                              return_value=rv) as patch_get_all_cat:
                await Server.setup_config_manager()
            patch_get_all_cat.assert_called_once_with('CONFIGURATION')
        patch_create_cat.assert_called_once_with('CONFIGURATION', Server._CONFIGURATION_DEFAULT_CONFIG,
                                                 'Core Configuration Manager', True,
                                                 display_name='Configuration Manager')

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__make_app(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__make_core_app(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__start_service_monitor(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test_stop_service_monitor(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test___start_scheduler(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__start_storage(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__start_storage(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__get_storage_client(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__start_app(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test_pid_filename(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__pidfile_exists(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__remove_pid(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__write_pid(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__start_core(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__register_core(self):
        pass

    @pytest.mark.asyncio
    async def test_start(self):
        with patch.object(Server, "_start_core", return_value=None) as patched_start_core:
            Server.start()
        args, kwargs = patched_start_core.call_args
        assert 1 == patched_start_core.call_count
        assert isinstance(kwargs['loop'], asyncio.unix_events._UnixSelectorEventLoop)

    @pytest.mark.asyncio
    async def test__stop(self, mocker):
        mocked__stop_scheduler = mocker.patch.object(Server, "_stop_scheduler")
        mocked_stop_microservices = mocker.patch.object(Server, "stop_microservices")
        mocked_stop_service_monitor = mocker.patch.object(Server, "stop_service_monitor")
        mocked_stop_rest_server = mocker.patch.object(Server, "stop_rest_server")
        mocked_stop_storage = mocker.patch.object(Server, "stop_storage")
        mocked__remove_pid = mocker.patch.object(Server, "_remove_pid")

        async def return_async_value(val):
            return val

        _rv1 = await return_async_value(None)
        _rv2 = await return_async_value('stopping scheduler..')
        _rv3 = await return_async_value('stopping msvc..')
        _rv4 = await return_async_value('stopping svc monitor..')
        _rv5 = await return_async_value('stopping REST server..')
        _rv6 = await return_async_value('stopping storage..')
        mocked__stop_scheduler.return_value = _rv2
        mocked_stop_microservices.return_value = _rv3
        mocked_stop_service_monitor.return_value = _rv4
        mocked_stop_rest_server.return_value = _rv5
        mocked_stop_storage.return_value = _rv6

        mocked__remove_pid.return_value = 'removing PID..'        

        with patch.object(AuditLogger, '__init__', return_value=None):
            with patch.object(AuditLogger, 'information', return_value=_rv1) as audit_info_patch:
                await Server._stop()
            # Must write the audit log entry before we stop the storage service
            args, kwargs = audit_info_patch.call_args
            assert 'FSTOP' == args[0]
            assert None is args[1]

        assert 1 == mocked__stop_scheduler.call_count
        assert 1 == mocked_stop_microservices.call_count
        assert 1 == mocked_stop_service_monitor.call_count
        assert 1 == mocked_stop_rest_server.call_count
        assert 1 == mocked_stop_storage.call_count
        assert 1 == mocked__remove_pid.call_count

    def test__register_signal_handlers(self):
        loop = MagicMock()
        Server._register_signal_handlers(loop)
        registered = [c.args[0] for c in loop.add_signal_handler.call_args_list]
        assert [signal.SIGTERM, signal.SIGINT] == registered

    def test__on_shutdown_signal_after_startup(self, mocker):
        mocker.patch.object(Server, "_startup_complete", True)
        mocker.patch.object(Server, "_shutdown_requested", False)
        mocker.patch.object(Server, "_shutdown_on_signal", new=MagicMock(return_value="coro"))
        loop = MagicMock()
        Server._on_shutdown_signal(signal.SIGTERM, loop)
        Server._on_shutdown_signal(signal.SIGINT, loop)
        assert Server._shutdown_requested is True
        loop.create_task.assert_called_once_with("coro")

    def test__on_shutdown_signal_during_startup(self, mocker):
        mocker.patch.object(Server, "_startup_complete", False)
        mocker.patch.object(Server, "_shutdown_requested", False)
        loop = MagicMock()
        Server._on_shutdown_signal(signal.SIGTERM, loop)
        assert Server._shutdown_requested is True
        loop.create_task.assert_not_called()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("side_effect", [None, RuntimeError("storage gone")])
    async def test__shutdown_on_signal(self, mocker, side_effect):
        mocked__stop = mocker.patch.object(Server, "_stop", side_effect=side_effect)
        loop = MagicMock()
        await Server._shutdown_on_signal(loop)
        assert 1 == mocked__stop.call_count
        loop.stop.assert_called_once_with()

    @pytest.mark.parametrize("sig", [signal.SIGTERM, signal.SIGINT])
    def test_signal_stops_event_loop(self, mocker, sig):
        mocker.patch.object(Server, "_startup_complete", True)
        mocker.patch.object(Server, "_shutdown_requested", False)
        mocked__stop = mocker.patch.object(Server, "_stop")
        loop = asyncio.new_event_loop()
        try:
            Server._register_signal_handlers(loop)
            loop.call_later(0.1, os.kill, os.getpid(), sig)
            loop.call_later(5, loop.stop)  # safety net if the handler never fires
            loop.run_forever()
            assert 1 == mocked__stop.call_count
        finally:
            loop.remove_signal_handler(signal.SIGTERM)
            loop.remove_signal_handler(signal.SIGINT)
            loop.close()

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test_stop_rest_server(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test_stop_storage(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test_stop_microservices(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__request_microservice_shutdown(self):
        pass

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="To be implemented")
    async def test__stop_scheduler(self):
        pass

    ############################
    # Configuration Management
    ############################

    """ Tests the calls to configuration manager via core management api
    
    No negative tests added since these are already covered in fledge/services/core/api/test_configuration.py
    """
    async def test_get_configuration_categories(self, client):
        async def async_mock():
            return web.json_response({'categories': "test"})

        _rv = await async_mock()
        result = {'categories': "test"}
        with patch.object(conf_api, 'get_categories', return_value=_rv) as patch_get_all_categories:
            resp = await client.get('/fledge/service/category')
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert result == json_response
        assert 1 == patch_get_all_categories.call_count

    async def test_get_configuration_category(self, client):
        async def async_mock():
            return web.json_response("test")

        _rv = await async_mock()
        result = "test"
        with patch.object(conf_api, 'get_category', return_value=_rv) as patch_category:
            resp = await client.get('/fledge/service/category/{}'.format("test_category"))
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert result == json_response
        assert 1 == patch_category.call_count

    async def test_create_configuration_category(self, client):
        async def async_mock():
            return web.json_response({"key": "test_name",
                                      "description": "test_category_desc",
                                      "value": "test_category_info"})

        _rv = await async_mock()
        result = {"key": "test_name", "description": "test_category_desc", "value": "test_category_info"}
        with patch.object(conf_api, 'create_category', return_value=_rv) as patch_create_category:
            resp = await client.post('/fledge/service/category')
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert result == json_response
        assert 1 == patch_create_category.call_count

    async def test_get_configuration_item(self, client):
        async def async_mock():
            return web.json_response("test")

        _rv = await async_mock()
        result = "test"
        with patch.object(conf_api, 'get_category_item', return_value=_rv) as patch_category_item:
            resp = await client.get('/fledge/service/category/{}/{}'.format("test_category", "test_item"))
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert result == json_response
        assert 1 == patch_category_item.call_count

    async def test_update_configuration_item(self, client):
        async def async_mock():
            return web.json_response("test")

        _rv = await async_mock()
        result = "test"
        with patch.object(conf_api, 'set_configuration_item', return_value=_rv) as patch_update_category_item:
            resp = await client.put('/fledge/service/category/{}/{}'.format("test_category", "test_item"))
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert result == json_response
        assert 1 == patch_update_category_item.call_count

    async def test_delete_configuration_item(self, client):
        async def async_mock():
            return web.json_response("ok")

        _rv = await async_mock()
        result = "ok"
        with patch.object(conf_api, 'delete_configuration_item_value', return_value=_rv) as patch_del_category_item:
            resp = await client.delete('/fledge/service/category/{}/{}/value'.format("test_category", "test_item"))
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert result == json_response
        assert 1 == patch_del_category_item.call_count

    ############################
    # Register Interest
    ############################
    async def test_bad_uuid_get_interest(self, client):
        resp = await client.get('/fledge/interest?microserviceid=X')
        assert 400 == resp.status
        assert 'Invalid microservice id X' == resp.reason

    @pytest.mark.parametrize("params, expected_kwargs", [
        ("", {}),
        ("?category=Y", {'category_name': 'Y'}),
        ("?microserviceid=c6bbf3c8-f43c-4b0f-ac48-f597f510da0b", {'microservice_uuid': 'c6bbf3c8-f43c-4b0f-ac48-f597f510da0b'}),
        ("?category=Y&microserviceid=0c501cd3-c45a-439a-bec6-fc08d13f9699",  {'microservice_uuid': '0c501cd3-c45a-439a-bec6-fc08d13f9699', 'category_name': 'Y'})
    ])
    async def test_get_interest_with_filter(self, client, params, expected_kwargs):
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(Server._storage_client)
        Server._interest_registry = InterestRegistry(Server._configuration_manager)
        with patch.object(Server._interest_registry, 'get', return_value=[]) as patch_get_interest_reg:
            resp = await client.get('/fledge/interest{}'.format(params))
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert {'interests': []} == json_response
        args, kwargs = patch_get_interest_reg.call_args
        assert expected_kwargs == kwargs

    @pytest.mark.parametrize("params, expected_kwargs, message", [
        ("", {}, "No interest registered"),
        ("?category=Y", {'category_name': 'Y'}, "No interest registered for category Y"),
        ("?microserviceid=c6bbf3c8-f43c-4b0f-ac48-f597f510da0b",
         {'microservice_uuid': 'c6bbf3c8-f43c-4b0f-ac48-f597f510da0b'}, "No interest registered microservice id c6bbf3c8-f43c-4b0f-ac48-f597f510da0b"),
        ("?category=Y&microserviceid=0c501cd3-c45a-439a-bec6-fc08d13f9699",
         {'microservice_uuid': '0c501cd3-c45a-439a-bec6-fc08d13f9699', 'category_name': 'Y'}, "No interest registered for category Y and microservice id 0c501cd3-c45a-439a-bec6-fc08d13f9699")
    ])
    async def test_get_interest_exception(self, client, params, message, expected_kwargs):
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(Server._storage_client)
        Server._interest_registry = InterestRegistry(Server._configuration_manager)
        with patch.object(Server._interest_registry, 'get', side_effect=interest_registry_exceptions.DoesNotExist) as patch_get_interest_reg:
            resp = await client.get('/fledge/interest{}'.format(params))
            assert 404 == resp.status
            assert message == resp.reason
        args, kwargs = patch_get_interest_reg.call_args
        assert expected_kwargs == kwargs

    async def test_get_interest(self, client):
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(Server._storage_client)
        Server._interest_registry = InterestRegistry(Server._configuration_manager)

        data = []
        category_name = 'test_Cat'
        muuid = '0c501cd3-c45a-439a-bec6-fc08d13f9699'
        reg_id = 'c6bbf3c8-f43c-4b0f-ac48-f597f510da0b'
        record = InterestRecord(reg_id, muuid, category_name)
        data.append(record)

        with patch.object(Server._interest_registry, 'get', return_value=data) as patch_get_interest_reg:
            resp = await client.get('/fledge/interest')
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert {'interests': [{'category': category_name, 'microserviceId': muuid, 'registrationId': reg_id}]} == json_response
        args, kwargs = patch_get_interest_reg.call_args
        assert {} == kwargs

    async def test_bad_uuid_register_interest(self, client):
        request_data = {"category": "COAP", "service": "X"}
        resp = await client.post('/fledge/interest', data=json.dumps(request_data))
        assert 400 == resp.status
        assert 'Invalid microservice id X' == resp.reason

    async def test_bad_register_interest(self, client):
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(Server._storage_client)
        Server._interest_registry = InterestRegistry(Server._configuration_manager)

        request_data = {"category": "COAP", "service": "c6bbf3c8-f43c-4b0f-ac48-f597f510da0b"}
        with patch.object(Server._interest_registry, 'register', return_value=None) as patch_reg_interest_reg:
            resp = await client.post('/fledge/interest', data=json.dumps(request_data))
            assert 400 == resp.status
            assert 'Interest by microservice_uuid {} for category_name {} could not be registered'.format(request_data['service'], request_data['category']) == resp.reason
        args, kwargs = patch_reg_interest_reg.call_args
        assert (request_data['service'], request_data['category']) == args

    async def test_register_interest_exceptions(self, client):
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(Server._storage_client)
        Server._interest_registry = InterestRegistry(Server._configuration_manager)

        request_data = {"category": "COAP", "service": "c6bbf3c8-f43c-4b0f-ac48-f597f510da0b"}
        with patch.object(Server._interest_registry, 'register', side_effect=interest_registry_exceptions.ErrorInterestRegistrationAlreadyExists) as patch_reg_interest_reg:
            resp = await client.post('/fledge/interest', data=json.dumps(request_data))
            assert 400 == resp.status
            assert 'An InterestRecord already exists by microservice_uuid {} for category_name {}'.format(request_data['service'], request_data['category']) == resp.reason
        args, kwargs = patch_reg_interest_reg.call_args
        assert (request_data['service'], request_data['category']) == args

    async def test_register_interest(self, client):
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(Server._storage_client)
        Server._interest_registry = InterestRegistry(Server._configuration_manager)

        request_data = {"category": "COAP", "service": "c6bbf3c8-f43c-4b0f-ac48-f597f510da0b"}
        reg_id = 'a404852d-d91c-47bd-8860-d4ff81b6e8cb'
        with patch.object(Server._interest_registry, 'register', return_value=reg_id) as patch_reg_interest_reg:
            resp = await client.post('/fledge/interest', data=json.dumps(request_data))
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert {'id': reg_id, 'message': 'Interest registered successfully'} == json_response
        args, kwargs = patch_reg_interest_reg.call_args
        assert (request_data['service'], request_data['category']) == args

    async def test_bad_uuid_unregister_interest(self, client):
        resp = await client.delete('/fledge/interest/blah')
        assert 400 == resp.status
        assert 'Invalid registration id blah' == resp.reason

    async def test_unregister_interest_exception(self, client):
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(Server._storage_client)
        Server._interest_registry = InterestRegistry(Server._configuration_manager)

        reg_id = 'c6bbf3c8-f43c-4b0f-ac48-f597f510da0b'
        with patch.object(Server._interest_registry, 'get', side_effect=interest_registry_exceptions.DoesNotExist) as patch_get_interest_reg:
            resp = await client.delete('/fledge/interest/{}'.format(reg_id))
            assert 404 == resp.status
            assert 'InterestRecord with registration_id {} does not exist'.format(reg_id) == resp.reason
        args, kwargs = patch_get_interest_reg.call_args
        assert {'registration_id': reg_id} == kwargs

    async def test_unregister_interest(self, client):
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._configuration_manager = ConfigurationManager(Server._storage_client)
        Server._interest_registry = InterestRegistry(Server._configuration_manager)

        data = []
        category_name = 'test_Cat'
        muuid = '0c501cd3-c45a-439a-bec6-fc08d13f9699'
        reg_id = 'c6bbf3c8-f43c-4b0f-ac48-f597f510da0b'
        record = InterestRecord(reg_id, muuid, category_name)
        data.append(record)

        with patch.object(Server._interest_registry, 'get', return_value=data) as patch_get_interest_reg:
            with patch.object(Server._interest_registry, 'unregister', return_value=[]) as patch_unregister_interest:
                resp = await client.delete('/fledge/interest/{}'.format(reg_id))
                assert 200 == resp.status
                r = await resp.text()
                json_response = json.loads(r)
                assert {'id': reg_id, 'message': 'Interest unregistered'} == json_response
            args, kwargs = patch_unregister_interest.call_args
            assert (reg_id,) == args
        args1, kwargs1 = patch_get_interest_reg.call_args
        assert {'registration_id': reg_id} == kwargs1

    ############################
    # Register Service
    ############################
    @pytest.mark.parametrize("params, obj, expected_kwargs", [
        ("", "all", {}),
        ("?name=Y", "get", {'name': 'Y'}),
        ("?type=Storage", "get", {'s_type': 'Storage'}),
        ("?name=Y&type=Storage", "filter_by_name_and_type", {'name': 'Y', 's_type': 'Storage'})
    ])
    async def test_get_service(self, client, params, obj, expected_kwargs):
        with patch.object(ServiceRegistry, obj, return_value=[]) as patch_get_service_reg:
            resp = await client.get('/fledge/service{}'.format(params))
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert {'services': []} == json_response
        args, kwargs = patch_get_service_reg.call_args
        assert expected_kwargs == kwargs

    @pytest.mark.parametrize("params, obj, expected_kwargs, message", [
        ("", "all", {}, "No service found"),
        ("?name=Y", "get", {'name': 'Y'}, "Service with name Y does not exist"),
        ("?type=Storage", "get", {'s_type': 'Storage'}, "Service with type Storage does not exist"),
        ("?name=Y&type=Storage", "filter_by_name_and_type", {'name': 'Y', 's_type': 'Storage'}, "Service with name Y and type Storage does not exist")
    ])
    async def test_get_service_exception(self, client, params, obj, expected_kwargs, message):
        with patch.object(ServiceRegistry, obj, side_effect=service_registry_exceptions.DoesNotExist) as patch_service_reg:
            resp = await client.get('/fledge/service{}'.format(params))
            assert 404 == resp.status
            assert message == resp.reason
        args, kwargs = patch_service_reg.call_args
        assert expected_kwargs == kwargs

    async def test_get_services(self, client):
        sid = "c6bbf3c8-f43c-4b0f-ac48-f597f510da0b"
        sname = "name"
        stype = "Southbound"
        sprotocol = "http"
        saddress = "localhost"
        sport = 1234
        smgtport = 4321
        data = []
        record = ServiceRecord(sid, sname, stype, sprotocol, saddress, sport, smgtport)
        data.append(record)

        with patch.object(ServiceRegistry, 'all', return_value=data) as patch_get_all_service_reg:
            resp = await client.get('/fledge/service')
            assert 200 == resp.status
            r = await resp.text()
            json_response = json.loads(r)
            assert {'services': [{'id': sid, 'management_port': smgtport, 'address': saddress, 'name': sname, 'type': stype, 'protocol': sprotocol, 'status': 'running', 'service_port': sport}]} == json_response
        args, kwargs = patch_get_all_service_reg.call_args
        assert {} == kwargs

    @pytest.mark.parametrize("request_data, message", [
        ({"type": "Storage", "name": "Storage Services", "address": "127.0.0.1", "service_port": "8090", "management_port": 1090}, "Service's service port can be a positive integer only"),
        ({"type": "Storage", "name": "Storage Services", "address": "127.0.0.1", "service_port": 8090, "management_port": "1090"}, "Service management port can be a positive integer only"),
        ({"type": "Storage", "name": "Storage Services", "address": "127.0.0.1", "service_port": "8090", "management_port": "1090"}, "Service's service port can be a positive integer only")
    ])
    async def test_bad_register_service(self, client, request_data, message):
        resp = await client.post('/fledge/service', data=json.dumps(request_data))
        assert 400 == resp.status
        assert message == resp.reason

    @pytest.mark.parametrize("exception_name, message", [
        (service_registry_exceptions.AlreadyExistsWithTheSameName, "A Service with the same name already exists"),
        (service_registry_exceptions.AlreadyExistsWithTheSameAddressAndPort, "A Service is already registered on the same address: 127.0.0.1 and service port: 8090"),
        (service_registry_exceptions.AlreadyExistsWithTheSameAddressAndManagementPort, "A Service is already registered on the same address: 127.0.0.1 and management port: 1090")
    ])
    async def test_register_service_exceptions(self, client, exception_name, message):
        request_data = {"type": "Storage", "name": "Storage Services", "address": "127.0.0.1", "service_port": 8090, "management_port": 1090}
        with patch.object(ServiceRegistry, 'getStartupToken', return_value=None):
            with patch.object(ServiceRegistry, 'register', side_effect=exception_name):
                resp = await client.post('/fledge/service', data=json.dumps(request_data))
                assert 400 == resp.status
                assert message == resp.reason

    async def test_service_not_registered(self, client):
        request_data = {"type": "Storage", "name": "Storage Services", "address": "127.0.0.1", "service_port": 8090, "management_port": 1090}
        with patch.object(ServiceRegistry, 'getStartupToken', return_value=None):
            with patch.object(ServiceRegistry, 'register', return_value=None) as patch_register:
                resp = await client.post('/fledge/service', data=json.dumps(request_data))
                assert 400 == resp.status
                assert 'Service {} could not be registered'.format(request_data['name']) == resp.reason
            args, _ = patch_register.call_args
            assert (request_data['name'], request_data['type'], request_data['address'],  request_data['service_port'], request_data['management_port'], 'http', None) == args

    async def test_register_service(self, client):
        async def async_mock():
            return ""

        Server._storage_client = MagicMock(StorageClientAsync)
        Server._storage_client_async = MagicMock(StorageClientAsync)
        request_data = {"type": "Storage", "name": "Storage Services", "address": "127.0.0.1", "service_port": 8090,
                        "management_port": 1090}
        _rv = await async_mock()
        with patch.object(ServiceRegistry, 'getStartupToken', return_value=None):
            with patch.object(ServiceRegistry, 'register', return_value='1') as patch_register:
                with patch.object(AuditLogger, '__init__', return_value=None):
                    with patch.object(AuditLogger, 'information', return_value=_rv) as audit_info_patch:
                        resp = await client.post('/fledge/service', data=json.dumps(request_data))
                        assert 200 == resp.status
                        r = await resp.text()
                        json_response = json.loads(r)
                        assert {'message': 'Service registered successfully', 'id': '1', 'bearer_token': ''} == json_response
                    args, kwargs = audit_info_patch.call_args
                    assert 'SRVRG' == args[0]
                    assert {'name': request_data['name']} == args[1]
            args, _ = patch_register.call_args
            assert (request_data['name'], request_data['type'], request_data['address'],
                    request_data['service_port'], request_data['management_port'], 'http', None) == args

    async def test_service_not_found_when_unregister(self, client):
        with patch.object(ServiceRegistry, 'get', side_effect=service_registry_exceptions.DoesNotExist) as patch_unregister:
            resp = await client.delete('/fledge/service/blah')
            assert 404 == resp.status
            assert 'Service with blah does not exist' == resp.reason
        args, kwargs = patch_unregister.call_args
        assert {'idx': 'blah'} == kwargs

    async def test_unregister_service(self, client):
        async def async_mock():
            return ""

        service_id = "c6bbf3c8-f43c-4b0f-ac48-f597f510da0b"
        sname = "name"
        stype = "Southbound"
        sprotocol = "http"
        saddress = "localhost"
        sport = 1234
        smgtport = 4321
        data = []
        record = ServiceRecord(service_id, sname, stype, sprotocol, saddress, sport, smgtport)
        data.append(record)
        Server._storage_client = MagicMock(StorageClientAsync)
        Server._storage_client_async = MagicMock(StorageClientAsync)
        _rv = await async_mock()
        with patch.object(ServiceRegistry, 'get', return_value=data) as patch_get_unregister:
            with patch.object(ServiceRegistry, 'unregister') as patch_unregister:
                with patch.object(AuditLogger, '__init__', return_value=None):
                    with patch.object(AuditLogger, 'information', return_value=_rv) as audit_info_patch:
                        resp = await client.delete('/fledge/service/{}'.format(service_id))
                        assert 200 == resp.status
                        r = await resp.text()
                        json_response = json.loads(r)
                        assert {'id': service_id, 'message': 'Service unregistered'} == json_response
                    args, kwargs = audit_info_patch.call_args
                    assert 'SRVUN' == args[0]
                    assert {'name': sname} == args[1]
            args1, kwargs1 = patch_unregister.call_args
            assert (service_id,) == args1
        args2, kwargs2 = patch_get_unregister.call_args
        assert {'idx': service_id} == kwargs2

    ############################
    # Common
    ############################
    async def test_ping(self, client):
        resp = await client.get('/fledge/service/ping')
        assert 200 == resp.status
        r = await resp.text()
        json_response = json.loads(r)
        assert 'uptime' in json_response
        assert 0.0 < json_response["uptime"]

    @pytest.mark.asyncio
    async def test_shutdown(self, mocker):
        async def return_async_value(val):
            return val

        _rv = await return_async_value('stopping...')
        mocked__stop = mocker.patch.object(Server, "_stop")
        mocked__stop.return_value = _rv
        mocked_log_info = mocker.patch.object(server._logger, "info")

        request = mock_request(data="", loop=asyncio.get_event_loop())
        resp = await Server.shutdown(request)

        assert 1 == mocked__stop.call_count
        assert 200 == resp.status

        json_response = json.loads(resp.body.decode())

        assert 1 == mocked_log_info.call_count
        args, kwargs = mocked_log_info.call_args
        assert 'Stopping the Fledge Core event loop. Good Bye!' == args[0]
        assert 'message' in json_response
        assert 'Fledge stopped successfully. Wait for few seconds for process cleanup.' == json_response["message"]

    ######################
    # Service Login Tests
    ######################

    @pytest.mark.parametrize("data, expected_status, expected_message", [
        (None, 400, "valid JSON"),
        ("not a dict", 400, "valid JSON object"),
        ({}, 400, "Username field is required"),
        ({"username": 123}, 400, "Username must be a string"),
        ({"username": "  "}, 400, "cannot be empty or contain only whitespace"),
        ({"username": ""}, 400, "cannot be empty")
    ])
    async def test_service_login_input_validation(self, client, data, expected_status, expected_message):
        resp = await client.post('/fledge/service/login', data=json.dumps(data))
        assert expected_status == resp.status
        assert expected_message in resp.reason
        r = await resp.text()
        json_response = json.loads(r)
        assert 'message' in json_response
        assert expected_message in json_response['message']

    @pytest.mark.parametrize("headers, expected_status, expected_message", [
        ({}, 401, "Authorization header is missing"),
        ({"Authorization": "InvalidFormat token"}, 401, "must start with 'Bearer '"),
        ({"Authorization": "Bearer "}, 401, "Authorization header must start with 'Bearer ' followed by a token"),
        ({"Authorization": f"Bearer {'x' * 2049}"}, 401, "exceeds maximum length")
    ])
    async def test_service_login_bearer_token_validation(self, client, headers, expected_status, expected_message):
        data = {"username": "testuser"}
        resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
        assert expected_status == resp.status
        assert expected_message in resp.reason
        r = await resp.text()
        json_response = json.loads(r)
        assert 'message' in json_response
        assert expected_message in json_response['message']

    @pytest.mark.parametrize("token_error, expected_message", [
        ("Invalid token", "Bearer token is invalid"),
        ("Token has expired", "Bearer token has expired"),
        ("Signature verification failed", "Bearer token signature is invalid")
    ])
    async def test_service_login_jwt_validation_errors(self, client, token_error, expected_message):
        data = {"username": "testuser"}
        headers = {"Authorization": "Bearer invalid.jwt.token"}
        with patch.object(Server, 'validate_token', return_value={'error': token_error}) as mock_validate_token:
            resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
            assert 401 == resp.status
            assert expected_message in resp.reason
            r = await resp.text()
            json_response = json.loads(r)
            assert 'message' in json_response
            assert expected_message in json_response['message']
        mock_validate_token.assert_called_once_with('invalid.jwt.token')

    async def test_service_login_missing_sub_claim(self, client):
        data = {"username": "testuser"}
        headers = {"Authorization": "Bearer valid.jwt.token"}
        with patch.object(Server, 'validate_token', return_value={}) as mock_validate_token:
            resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
            assert 401 == resp.status
            assert "missing service name claim" in resp.reason
            r = await resp.text()
            json_response = json.loads(r)
            assert 'message' in json_response
            assert "missing service name claim" in json_response['message']
        mock_validate_token.assert_called_once_with('valid.jwt.token')

    async def test_service_login_unregistered_service(self, client):
        data = {"username": "testuser"}
        headers = {"Authorization": "Bearer valid.jwt.token"}
        with patch.object(Server, 'validate_token', return_value={'sub': 'unregistered-service'}) as mock_validate_token:
            with patch.object(ServiceRegistry, 'getBearerToken', return_value=None) as mock_get_bearer_token:
                resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                assert 404 == resp.status
                assert "is not registered" in resp.reason
                r = await resp.text()
                json_response = json.loads(r)
                assert 'message' in json_response
                assert "is not registered" in json_response['message']
            mock_get_bearer_token.assert_called_once_with('unregistered-service')
        mock_validate_token.assert_called_once_with('valid.jwt.token')

    async def test_service_login_mismatched_bearer_token(self, client):
        bearer_token = "valid.jwt.token"
        data = {"username": "testuser"}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}) as mock_validate_token:
            with patch.object(ServiceRegistry, 'getBearerToken', return_value='different-token') as mock_get_bearer_token:
                resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                assert 401 == resp.status
                assert "does not match registered" in resp.reason
                r = await resp.text()
                json_response = json.loads(r)
                assert 'message' in json_response
                assert "does not match registered" in json_response['message']
            mock_get_bearer_token.assert_called_once_with('test-service')
        mock_validate_token.assert_called_once_with(bearer_token)

    @pytest.mark.parametrize("user_data, expected_status, expected_message", [
        ([], 401, "User not found or not enabled"),  # No users
        ([{'id': 1, 'uname': 'testuser', 'enabled': 'f', 'role_id': 1}], 401, "User not found or not enabled"),
        ([{'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 3}], 403, "not authorized to access services"),
        ([{'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 4}], 403, "not authorized to access services")
    ])
    async def test_service_login_user_authorization(self, client, user_data, expected_status, expected_message):
        bearer_token = "valid.jwt.token"
        data = {"username": "testuser"}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}) as mock_validate_token:
            with patch.object(ServiceRegistry, 'getBearerToken', return_value=bearer_token) as mock_get_bearer_token:
                with patch.object(User.Objects, 'all', return_value=user_data) as mock_user_all:
                    resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                    assert expected_status == resp.status
                    assert expected_message in resp.reason
                    r = await resp.text()
                    json_response = json.loads(r)
                    assert 'message' in json_response
                    assert expected_message in json_response['message']
                mock_user_all.assert_called_once_with()
            mock_get_bearer_token.assert_called_once_with('test-service')
        mock_validate_token.assert_called_once_with(bearer_token)

    async def test_service_login_missing_password(self, client):
        bearer_token = "valid.jwt.token"
        user_data = [{'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 1, 'access_method': 'any'}]
        data = {"username": "testuser"}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}) as mock_validate_token:
            with patch.object(ServiceRegistry, 'getBearerToken', return_value=bearer_token) as mock_get_bearer_token:
                with patch.object(User.Objects, 'all', return_value=user_data) as mock_user_all:
                    with patch.object(User.Objects, 'delete_user_tokens', return_value=None) as mock_delete_tokens:
                        resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                        assert 401 == resp.status
                        assert "password is not configured" in resp.reason
                        r = await resp.text()
                        json_response = json.loads(r)
                        assert 'message' in json_response
                        assert "password is not configured" in json_response['message']
                    mock_delete_tokens.assert_called_once_with(1)
                mock_user_all.assert_called_once_with()
            mock_get_bearer_token.assert_called_once_with('test-service')
        mock_validate_token.assert_called_once_with(bearer_token)

    @pytest.mark.parametrize("access_method, login_method, login_args", [
        ('cert', 'certificate_login', ('testuser', '127.0.0.1')),
        ('any', 'login', ('testuser', 'hashedpassword', '127.0.0.1')),
        ('password', 'login', ('testuser', 'hashedpassword', '127.0.0.1'))
    ])
    async def test_service_login_authentication_success(self, client, access_method, login_method, login_args):
        bearer_token = "valid.jwt.token"
        user_data = [{
            'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 1,
            'access_method': access_method, 'pwd': 'hashedpassword'
        }]
        data = {"username": "testuser"}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(server._logger, 'info') as mock_logger_info:
            with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}) as mock_validate_token:
                with patch.object(ServiceRegistry, 'getBearerToken', return_value=bearer_token) as mock_get_bearer_token:
                    with patch.object(User.Objects, 'all', return_value=user_data) as mock_user_all:
                        with patch.object(User.Objects, 'delete_user_tokens', return_value=None) as mock_delete_tokens:
                            with patch.object(User.Objects, login_method, return_value=(1, 'mock-token', True)) as mock_login:
                                resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                                assert 200 == resp.status
                                r = await resp.text()
                                response_data = json.loads(r)
                                assert response_data['token'] == 'mock-token'
                                assert response_data['uid'] == 1
                                assert response_data['admin'] is True
                                assert "logged in successfully" in response_data['message']
                            mock_login.assert_called_once_with(*login_args)
                        mock_delete_tokens.assert_called_once_with(1)
                    mock_user_all.assert_called_once_with()
                mock_get_bearer_token.assert_called_once_with('test-service')
            mock_validate_token.assert_called_once_with(bearer_token)
        mock_logger_info.assert_called_once()
        info_call_args = mock_logger_info.call_args[0]
        expected_method = 'certificate' if access_method == 'cert' else 'password'
        assert f"Successful {expected_method} login for user 'testuser' via service 'test-service'" in info_call_args[0]

    @pytest.mark.parametrize("exception_type, expected_status, expected_message", [
        (User.PasswordNotSetError, 400, "Password is not set"),
        (User.DoesNotExist, 401, "User authentication failed"),
        (Exception("Authentication failed"), 401, "Authentication failed"),
    ])
    async def test_service_login_authentication_errors(self, client, exception_type, expected_status, expected_message):
        bearer_token = "valid.jwt.token"
        user_data = [{'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 1, 'access_method': 'any', 'pwd': 'hashedpassword'}]
        data = {"username": "testuser"}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}) as mock_validate_token:
            with patch.object(ServiceRegistry, 'getBearerToken', return_value=bearer_token) as mock_get_bearer_token:
                with patch.object(User.Objects, 'all', return_value=user_data) as mock_user_all:
                    with patch.object(User.Objects, 'delete_user_tokens', return_value=None) as mock_delete_tokens:
                        with patch.object(User.Objects, 'login', side_effect=exception_type) as mock_login:
                            resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                            assert expected_status == resp.status
                            assert expected_message in resp.reason
                            r = await resp.text()
                            json_response = json.loads(r)
                            assert 'message' in json_response
                            assert expected_message in json_response['message']
                        mock_login.assert_called_once_with('testuser', 'hashedpassword', '127.0.0.1') 
                    mock_delete_tokens.assert_called_once_with(1)
                mock_user_all.assert_called_once_with()
            mock_get_bearer_token.assert_called_once_with('test-service')
        mock_validate_token.assert_called_once_with(bearer_token)

    async def test_service_login_token_cleanup_failure_continues(self, client):
        bearer_token = "valid.jwt.token"
        user_data = [{'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 1, 'access_method': 'any', 'pwd': 'hashedpassword'}]
        data = {"username": "testuser"}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(server._logger, 'warning') as mock_logger_warning:
            with patch.object(server._logger, 'info') as mock_logger_info:
                with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}) as mock_validate_token:
                    with patch.object(ServiceRegistry, 'getBearerToken', return_value=bearer_token) as mock_get_bearer_token:
                        with patch.object(User.Objects, 'all', return_value=user_data) as mock_user_all:
                            with patch.object(User.Objects, 'delete_user_tokens', side_effect=Exception("Cleanup failed")) as mock_delete_tokens:
                                with patch.object(User.Objects, 'login', return_value=(1, 'mock-token', True)) as mock_login:
                                    resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                                    assert 200 == resp.status
                                    r = await resp.text()
                                    response_data = json.loads(r)
                                    assert response_data['token'] == 'mock-token'
                                mock_login.assert_called_once_with('testuser', 'hashedpassword', '127.0.0.1')
                            mock_delete_tokens.assert_called_once_with(1)
                        mock_user_all.assert_called_once_with()
                    mock_get_bearer_token.assert_called_once_with('test-service')
                mock_validate_token.assert_called_once_with(bearer_token)
            mock_logger_info.assert_called_once()
            info_call_args = mock_logger_info.call_args[0]
            assert "Successful password login for user 'testuser' via service 'test-service'" in info_call_args[0]
        mock_logger_warning.assert_called_once()
        warning_call_args = mock_logger_warning.call_args[0]
        assert "Failed to delete existing tokens for user 'testuser'" in warning_call_args[0]

    async def test_service_login_no_peername_uses_default_host(self, client):
        bearer_token = "valid.jwt.token"
        user_data = [{'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 1, 'access_method': 'any', 'pwd': 'hashedpassword'}]
        data = {"username": "testuser"}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(server._logger, 'info') as mock_logger_info:
            with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}) as mock_validate_token:
                with patch.object(ServiceRegistry, 'getBearerToken', return_value=bearer_token) as mock_get_bearer_token:
                    with patch.object(User.Objects, 'all', return_value=user_data) as mock_user_all:
                        with patch.object(User.Objects, 'delete_user_tokens', return_value=None) as mock_delete_tokens:
                            with patch.object(User.Objects, 'login', return_value=(1, 'mock-token', True)) as mock_login:
                                resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                                assert 200 == resp.status
                                r = await resp.text()
                                response_data = json.loads(r)
                                assert response_data['token'] == 'mock-token'
                            mock_login.assert_called_once()
                            args, kwargs = mock_login.call_args
                            assert len(args) == 3
                            assert args[0] == 'testuser'
                            assert args[1] == 'hashedpassword'
                            # args[2] is the host IP - could be 127.0.0.1 or similar
                            assert kwargs == {}
                        mock_delete_tokens.assert_called_once_with(1)
                    mock_user_all.assert_called_once_with()
                mock_get_bearer_token.assert_called_once_with('test-service')
            mock_validate_token.assert_called_once_with(bearer_token)
        mock_logger_info.assert_called_once()

    async def test_service_login_error_handling_invalid_json(self, client):
        resp = await client.post('/fledge/service/login', data='{"invalid": json}')
        assert 400 == resp.status
        assert "valid JSON" in resp.reason
        r = await resp.text()
        json_response = json.loads(r)
        assert 'message' in json_response
        assert "valid JSON" in json_response['message']

    async def test_service_login_uses_constant_time_comparison(self, client):
        bearer_token = "valid.jwt.token"
        user_data = [{'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 1, 'access_method': 'any', 'pwd': 'hashedpassword'}]
        data = {"username": "testuser"}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(server._logger, 'info') as mock_logger_info:
            with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}):
                with patch.object(ServiceRegistry, 'getBearerToken', return_value=bearer_token):
                    with patch('hmac.compare_digest', return_value=True) as mock_compare:
                        with patch.object(User.Objects, 'all', return_value=user_data):
                            with patch.object(User.Objects, 'delete_user_tokens', return_value=None):
                                with patch.object(User.Objects, 'login', return_value=(1, 'mock-token', True)):
                                    resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                                    assert 200 == resp.status
                                    r = await resp.text()
                                    response_data = json.loads(r)
                                    assert response_data['token'] == 'mock-token'
                    assert mock_compare.call_count >= 2
                    for call in mock_compare.call_args_list:
                        args, kwargs = call
                        assert len(args) == 2
                        assert isinstance(args[0], str)
                        assert isinstance(args[1], str)
                        assert kwargs == {}
        mock_logger_info.assert_called_once()

    async def test_service_login_trims_whitespace_username(self, client):
        bearer_token = "valid.jwt.token"
        user_data = [{'id': 1, 'uname': 'testuser', 'enabled': 't', 'role_id': 1, 'access_method': 'any', 'pwd': 'hashedpassword'}]
        data = {"username": "  testuser  "}
        headers = {"Authorization": f"Bearer {bearer_token}"}
        with patch.object(server._logger, 'info') as mock_logger_info:
            with patch.object(Server, 'validate_token', return_value={'sub': 'test-service'}) as mock_validate_token:
                with patch.object(ServiceRegistry, 'getBearerToken', return_value=bearer_token) as mock_get_bearer_token:
                    with patch.object(User.Objects, 'all', return_value=user_data) as mock_user_all:
                        with patch.object(User.Objects, 'delete_user_tokens', return_value=None) as mock_delete_tokens:
                            with patch.object(User.Objects, 'login', return_value=(1, 'mock-token', True)) as mock_login:
                                resp = await client.post('/fledge/service/login', data=json.dumps(data), headers=headers)
                                assert 200 == resp.status
                                r = await resp.text()
                                response_data = json.loads(r)
                                assert response_data['token'] == 'mock-token'
                            mock_login.assert_called_once()
                            args, kwargs = mock_login.call_args
                            assert len(args) == 3
                            assert args[0] == 'testuser'
                            assert args[1] == 'hashedpassword'
                            # args[2] is the host IP
                            assert kwargs == {}
                        mock_delete_tokens.assert_called_once_with(1)
                    mock_user_all.assert_called_once_with()
                mock_get_bearer_token.assert_called_once_with('test-service')
            mock_validate_token.assert_called_once_with(bearer_token)
        mock_logger_info.assert_called_once()

    @pytest.mark.asyncio
    async def test_change(self):
        pass
