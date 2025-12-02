from unittest.mock import patch

import pytest

from app.tests.mixins import InteractsWithDateTimeFormatsMixin


class TestBlastingAPI(InteractsWithDateTimeFormatsMixin):
    @pytest.mark.anyio
    async def test_list_blasting(self, async_client, _list_blasting_result) -> None:
        params = {
            'quarry_id': 5,
            'start_date': self.utc_datetime_iso_zulu(years=-1),
            'end_date': self.utc_datetime_iso_zulu(years=1),
        }

        with (
            patch('app.repositories.blasting.BlastingRepository.list_by_date_range',
                  return_value=_list_blasting_result['items']),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.get('/api/v1/blasting', params=params)

        assert response.json() == _list_blasting_result
        assert response.status_code == 200

    @pytest.mark.anyio
    async def test_create_blasting(
            self,
            async_client,
            _blasting_request_payload,
            _blasting_response,
    ) -> None:
        with (
            patch('app.repositories.blasting.BlastingRepository.create', return_value=_blasting_response),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.post('/api/v1/blasting', json=_blasting_request_payload)

        assert response.status_code == 201
        assert response.json()['id'] == _blasting_response['id']

    @pytest.mark.anyio
    async def test_bulk_create_blasting(self, async_client, _blasting_request_payload):
        bulk_payload = {'objects': [_blasting_request_payload, _blasting_request_payload]}

        with (
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.post('/api/v1/blasting-bulk', json=bulk_payload)

        assert response.status_code == 201
        assert response.json() == {'success': True}

    @pytest.mark.anyio
    async def test_find_blasting(self, async_client, _blasting_response):
        with (
            patch('app.repositories.blasting.BlastingRepository.find', return_value=_blasting_response),
        ):
            response = await async_client.get('/api/v1/blasting/1')

        assert response.status_code == 200
        assert response.json() == _blasting_response

    @pytest.mark.anyio
    async def test_find_blasting_not_found(self, async_client):
        with patch('app.api.v1.blasting.BlastingRepository.find', return_value=None):
            response = await async_client.get('/api/v1/blasting/999')

        assert response.status_code == 404
        assert response.json()['detail']

    @pytest.mark.anyio
    async def test_update_blasting(
            self,
            async_client,
            _blasting_request_payload,
            _blasting_response,
    ):
        with (
            patch('app.repositories.blasting.BlastingRepository.update', return_value=_blasting_response),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.put('/api/v1/blasting/2', json=_blasting_request_payload)

        assert response.status_code == 200
        assert response.json()['id'] == _blasting_response['id']

    @pytest.mark.anyio
    async def test_bulk_update_blasting(self, async_client, _blasting_request_payload):
        bulk_payload = {
            'objects': [
                dict(_blasting_request_payload, id=10),
                dict(_blasting_request_payload, id=11),
            ]
        }

        with (
            patch('app.repositories.blasting.BlastingRepository.update', return_value=_blasting_request_payload),
            patch('app.repositories.quarry.QuarryRepository.exists', return_value=True),
        ):
            response = await async_client.put('/api/v1/blasting-bulk', json=bulk_payload)

        assert response.status_code == 200
        assert response.json() == {'success': True}

    @pytest.mark.anyio
    async def test_delete_blasting(self, async_client):
        with patch('app.repositories.blasting.BlastingRepository.delete', return_value=None):
            response = await async_client.delete('/api/v1/blasting/12')

        assert response.status_code == 204
        assert response.content == b''

    @pytest.mark.anyio
    async def test_bulk_delete_blasting(self, async_client):
        payload = {'ids': [1, 2, 3]}

        with patch('app.repositories.blasting.BlastingRepository.delete', return_value=None):
            response = await async_client.request('DELETE', '/api/v1/blasting-bulk', json=payload)

        assert response.status_code == 204

    @pytest.fixture
    def _blasting_request_payload(self):
        return {
            'quarry_id': 1,
            'start_date': self.utc_datetime_iso_zulu(),
            'end_date': self.utc_datetime_iso_zulu(2),
            'coordinates': [
                {'lat': 0.0, 'lng': 0.0},
                {'lat': 0.0, 'lng': 1.0},
                {'lat': 1.0, 'lng': 1.0},
            ],
        }

    @pytest.fixture
    def _list_blasting_result(self, _blasting_response) -> dict:
        return {
            'items': [
                _blasting_response,
                _blasting_response,
            ],
            'page': None,
            'per_page': None,
            'total': None,
        }

    @pytest.fixture
    def _blasting_response(self, _blasting_geojson_data):
        now = self.utc_datetime_iso_zulu()

        return {
            'id': 1,
            'quarry_id': 1,
            'geojson_data': _blasting_geojson_data,
            'start_time': now,
            'end_time': self.utc_datetime_iso_zulu(1),
            'created_at': now,
            'updated_at': now,
        }

    @pytest.fixture
    def _blasting_geojson_data(self):
        return {
            'type': 'FeatureCollection',
            'features': [
                {
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Polygon',
                        'coordinates': [
                            [
                                [
                                    59.811027,
                                    58.17421
                                ],
                                [
                                    59.81845,
                                    58.173803
                                ],
                                [
                                    59.817077,
                                    58.171268
                                ],
                                [
                                    59.81549,
                                    58.167194
                                ],
                                [
                                    59.811027,
                                    58.17421
                                ]
                            ]
                        ]
                    },
                    'properties': {}
                }
            ]
        }
