#################################################################################
# Eclipse Tractus-X - Industry Core Hub Backend
#
# Copyright (c) 2026 Sopra Steria SE - https://www.soprasteria.de/
# Copyright (c) 2026 Contributors to the Eclipse Foundation
#
# Author: Matthias Buchhorn-Roth <matthias.buchhorn@sopra.com>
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
#################################################################################

import unittest
from unittest.mock import Mock
from uuid import uuid4

from managers.enablement_services.provider.dtr_provider_manager import DtrProviderManager
from tools.exceptions import InvalidError


def _manager(scheme: str, **kwargs) -> DtrProviderManager:
    manager = DtrProviderManager(
        dtr_url="https://dtr.example",
        dtr_lookup_url="https://dtr.example",
        api_path="/api/v3",
        connector_controlplane_hostname=f"{scheme}://controlplane.example",
        connector_controlplane_catalog_path="/api/v1/dsp",
        connector_dataplane_hostname=f"{scheme}://dataplane.example",
        connector_dataplane_public_path="/api/public",
        **kwargs,
    )
    manager.aas_service = Mock()
    return manager


def _create(manager: DtrProviderManager):
    return manager.create_submodel_descriptor(
        aas_id=uuid4(),
        submodel_id=uuid4(),
        semantic_id="urn:samm:io.catenax.part_type_information:1.0.0#PartTypeInformation",
        connector_asset_id="asset-1",
    )


class TestRequireHttps(unittest.TestCase):

    def test_https_is_accepted_by_default(self):
        manager = _manager("https")
        _create(manager)
        manager.aas_service.create_submodel_descriptor.assert_called_once()

    def test_http_is_rejected_by_default(self):
        with self.assertRaises(InvalidError):
            _create(_manager("http"))

    def test_http_is_accepted_when_https_is_not_required(self):
        manager = _manager("http", require_https=False)
        _create(manager)
        manager.aas_service.create_submodel_descriptor.assert_called_once()


if __name__ == "__main__":
    unittest.main()
