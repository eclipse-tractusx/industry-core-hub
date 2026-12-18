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

import json
import unittest
from unittest.mock import Mock
from uuid import uuid4

from tractusx_sdk.industry.models.aas.v3 import ShellDescriptor

from managers.enablement_services.provider.dtr_provider_manager import DtrProviderManager

MANUFACTURER = "BPNL000000000001"
CUSTOMER = "BPNL000000000002"


def _ref(bpn: str) -> dict:
    return {"type": "ExternalReference", "keys": [{"type": "GlobalReference", "value": bpn}]}


class TestResharingKeepsSupplementalSemanticIdsValid(unittest.TestCase):
    """The registry returns supplementalSemanticIds as [] when there are none, but rejects [] on write."""

    def setUp(self):
        self.manager = DtrProviderManager(
            dtr_url="https://dtr.example",
            dtr_lookup_url="https://dtr.example",
            api_path="/api/v3",
            connector_controlplane_hostname="https://controlplane.example",
            connector_controlplane_catalog_path="/api/v1/dsp",
            connector_dataplane_hostname="https://dataplane.example",
            connector_dataplane_public_path="/api/public",
        )
        self.aas_id = uuid4()
        self.global_id = uuid4()
        self.manager.aas_service = Mock()
        # The shell as the registry returns it: every specificAssetId carries "supplementalSemanticIds": []
        self.manager.aas_service.get_asset_administration_shell_descriptor_by_id.return_value = ShellDescriptor(**{
            "id": self.aas_id.urn,
            "globalAssetId": self.global_id.urn,
            "specificAssetIds": [
                {"name": "manufacturerId", "value": MANUFACTURER, "externalSubjectId": _ref(MANUFACTURER),
                 "supplementalSemanticIds": []},
                {"name": "manufacturerPartId", "value": "MPI-1", "externalSubjectId": _ref(MANUFACTURER),
                 "supplementalSemanticIds": []},
                {"name": "digitalTwinType", "value": "PartType", "externalSubjectId": _ref(MANUFACTURER),
                 "supplementalSemanticIds": []},
                # not touched by the update: the registry's [] is sent back as it was read
                {"name": "van", "value": "VAN-1", "externalSubjectId": _ref(MANUFACTURER),
                 "supplementalSemanticIds": []},
            ],
            "submodelDescriptors": [],
        })

    def test_update_sends_no_empty_supplemental_semantic_ids(self):
        self.manager.create_or_update_shell_descriptor(
            aas_id=self.aas_id,
            global_id=self.global_id,
            manufacturer_id=MANUFACTURER,
            manufacturer_part_id="MPI-1",
            customer_part_ids={"CPI-1": CUSTOMER},
            digital_twin_type="PartType",
        )

        update = self.manager.aas_service.update_asset_administration_shell_descriptor
        update.assert_called_once()
        sent = update.call_args.kwargs["shell_descriptor"]
        for specific_asset_id in sent.specific_asset_ids:
            self.assertTrue(
                specific_asset_id.supplemental_semantic_ids is None or specific_asset_id.supplemental_semantic_ids,
                f"{specific_asset_id.name} is sent with supplementalSemanticIds: []",
            )
        payload = json.loads(sent.to_json_string())
        for specific_asset_id in payload["specificAssetIds"]:
            self.assertNotEqual(specific_asset_id.get("supplementalSemanticIds"), [])


if __name__ == "__main__":
    unittest.main()
