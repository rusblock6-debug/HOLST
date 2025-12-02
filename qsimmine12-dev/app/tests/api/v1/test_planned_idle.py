from unittest.mock import patch

import pytest

from app.tests.mixins import InteractsWithDateTimeFormatsMixin


class TestPlannedIdleAPI(InteractsWithDateTimeFormatsMixin):
    @pytest.mark.anyio
    async def test_list_planned_idle(self, async_client, _list_planned_idle_result):
        params = {
            'quarry_id': 5,
            'vehicle_id': 10,
            'vehicle_type': 'truck',
            'start_time': self.utc_datetime_iso_zulu(years=-1),
            'end_time': self.utc_datetime_iso_zulu(years=1),
        }

        with (
            patch('app.repositories.planned_idle.PlannedIdleRepository.list_by_date_range',
                  return_value=_list_planned_idle_result['items']),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.get('/api/v1/planned-idle', params=params)

        assert response.status_code == 200
        assert response.json() == _list_planned_idle_result

    @pytest.mark.anyio
    async def test_create_planned_idle(
        self,
        async_client,
        _planned_idle_request_payload,
        _planned_idle_response,
    ):
        with (
            patch('app.repositories.planned_idle.PlannedIdleRepository.create', return_value=_planned_idle_response),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.post(
                '/api/v1/planned-idle', json=_planned_idle_request_payload,
            )

        assert response.status_code == 201
        assert response.json()['id'] == _planned_idle_response['id']

    @pytest.mark.anyio
    async def test_bulk_create_planned_idle(
        self,
        async_client,
        _planned_idle_request_payload,
    ):
        bulk_payload = {'objects': [_planned_idle_request_payload, _planned_idle_request_payload]}

        with (
            patch('app.repositories.planned_idle.PlannedIdleRepository.create', return_value=_planned_idle_request_payload),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.post('/api/v1/planned-idle-bulk', json=bulk_payload)

        assert response.status_code == 201
        assert response.json() == {'success': True}

    @pytest.mark.anyio
    async def test_find_planned_idle(self, async_client, _planned_idle_response):
        with patch('app.repositories.planned_idle.PlannedIdleRepository.find', return_value=_planned_idle_response):
            response = await async_client.get('/api/v1/planned-idle/1')

        assert response.status_code == 200
        assert response.json() == _planned_idle_response

    @pytest.mark.anyio
    async def test_find_planned_idle_not_found(self, async_client):
        with patch('app.repositories.planned_idle.PlannedIdleRepository.find', return_value=None):
            response = await async_client.get('/api/v1/planned-idle/999')

        assert response.status_code == 404
        assert response.json()['detail']

    @pytest.mark.anyio
    async def test_update_planned_idle(
        self,
        async_client,
        _planned_idle_request_payload,
        _planned_idle_response,
    ):
        with (
            patch('app.repositories.planned_idle.PlannedIdleRepository.update', return_value=_planned_idle_response),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.put(
                '/api/v1/planned-idle/2', json=_planned_idle_request_payload,
            )

        assert response.status_code == 200
        assert response.json()['id'] == _planned_idle_response['id']

    @pytest.mark.anyio
    async def test_bulk_update_planned_idle(self, async_client, _planned_idle_request_payload):
        bulk_payload = {
            'objects': [
                dict(_planned_idle_request_payload, id=10),
                dict(_planned_idle_request_payload, id=11),
            ]
        }

        with (
            patch('app.repositories.planned_idle.PlannedIdleRepository.update', return_value=_planned_idle_request_payload),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.put('/api/v1/planned-idle-bulk', json=bulk_payload)

        assert response.status_code == 200
        assert response.json() == {'success': True}

    @pytest.mark.anyio
    async def test_delete_planned_idle(self, async_client):
        with patch('app.repositories.planned_idle.PlannedIdleRepository.delete', return_value=None):
            response = await async_client.delete('/api/v1/planned-idle/12')

        assert response.status_code == 204
        assert response.content == b''

    @pytest.mark.anyio
    async def test_bulk_delete_planned_idle(self, async_client):
        payload = {'ids': [1, 2, 3]}

        with patch('app.repositories.planned_idle.PlannedIdleRepository.delete_where_in', return_value=None):
            response = await async_client.request('DELETE', '/api/v1/planned-idle-bulk', json=payload)

        assert response.status_code == 204

    @pytest.fixture
    def _planned_idle_request_payload(self):
        return {
            'quarry_id': 1,
            'vehicle_id': 42,
            'vehicle_type': 'truck',
            'start_time': self.utc_datetime_iso_zulu(),
            'end_time': self.utc_datetime_iso_zulu(2),
        }

    @pytest.fixture
    def _planned_idle_response(self):
        now = self.utc_datetime_iso_zulu()

        return {
            'id': 1,
            'quarry_id': 1,
            'vehicle_id': 42,
            'vehicle_type': 'truck',
            'start_time': now,
            'end_time': self.utc_datetime_iso_zulu(1),
            'created_at': now,
            'updated_at': now,
        }

    @pytest.fixture
    def _list_planned_idle_result(self, _planned_idle_response):
        return {
            'items': [
                _planned_idle_response,
                _planned_idle_response,
            ],
            'page': None,
            'per_page': None,
            'total': None,
        }

