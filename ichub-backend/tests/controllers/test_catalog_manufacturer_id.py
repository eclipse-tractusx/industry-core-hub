#################################################################################
# Eclipse Tractus-X - Industry Core Hub Backend
#
# Copyright (c) 2026 Contributors to the Eclipse Foundation
#
# See the NOTICE file(s) distributed with this work for additional
# information regarding copyright ownership.
#
# This program and the accompanying materials are made available under the
# terms of the Apache License, Version 2.0 which is available at
# https://www.apache.org/licenses/LICENSE-2.0.
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the
# License for the specific language govern in permissions and limitations
# under the License.
#
# SPDX-License-Identifier: Apache-2.0

"""Validate the manufacturer before catalog or twin creation can write data."""

from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from controllers.fastapi.routers.provider.v1 import part_management, twin_management


@pytest.fixture
def client():
    app = FastAPI()
    for router in (part_management.router, twin_management.router):
        app.include_router(router, prefix="/v1")
        for dependency in router.dependencies:
            app.dependency_overrides[dependency.dependency] = lambda: True
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.mark.parametrize("manufacturer_id", ["", "   ", "BPNL123", "BPNS0000000093Q7", "BPNL0000000093Q!"])
@pytest.mark.parametrize(
    "path, service, method",
    [
        ("/v1/part-management/catalog-part", part_management.part_management_service, "create_catalog_part"),
        ("/v1/twin-management/catalog-part-twin", twin_management.twin_management_service, "create_catalog_part_twin"),
    ],
)
def test_invalid_manufacturer_stops_before_service(client, manufacturer_id, path, service, method):
    payload = {"manufacturerId": manufacturer_id, "manufacturerPartId": "P1", "name": "Sensor"}
    with patch.object(service, method, return_value={}) as create:
        response = client.post(path, json=payload)

    create.assert_not_called()
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "manufacturerId"]


def test_valid_manufacturer_reaches_both_services(client):
    part = {"manufacturerId": "BPNL0000000093Q7", "manufacturerPartId": "P1"}
    with patch.object(part_management.part_management_service, "create_catalog_part",
                      return_value={**part, "name": "Sensor", "status": 0}) as create:
        response = client.post("/v1/part-management/catalog-part", json={**part, "name": "Sensor"})
        assert response.status_code == 200
        assert create.call_args.args[0].manufacturer_id == part["manufacturerId"]

    twin = {
        "globalId": "00000000-0000-4000-8000-000000000001",
        "dtrAasId": "00000000-0000-4000-8000-000000000002",
        "createdDate": "2026-01-01T00:00:00Z",
        "modifiedDate": "2026-01-01T00:00:00Z",
    }
    with patch.object(twin_management.twin_management_service, "create_catalog_part_twin",
                      return_value=twin) as register:
        response = client.post("/v1/twin-management/catalog-part-twin", json=part)
        assert response.status_code == 200
        assert register.call_args.args[0].manufacturer_id == part["manufacturerId"]
