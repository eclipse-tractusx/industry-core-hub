#################################################################################
# Eclipse Tractus-X - Industry Core Hub Backend
#
# Copyright (c) 2026 LKS Next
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
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.
#
# SPDX-License-Identifier: Apache-2.0
#################################################################################

"""
Builds the submodel adapter from the shipped ``config/configuration.yml`` and runs a
full write/read/delete cycle through SubmodelServiceManager (issue #724).
"""

import copy
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

import pytest
import yaml

from managers.config.config_manager import ConfigManager
from managers.enablement_services.submodel_service_manager import SubmodelServiceManager

SHIPPED_CONFIG = Path(__file__).resolve().parents[3] / "config" / "configuration.yml"
SEMANTIC_ID = "urn:samm:io.catenax.serial_part:3.0.0#SerialPart"


@pytest.fixture
def shipped_file_system_config(tmp_path):
    """Load the shipped dispatcher section, only redirecting root_path to a temp dir."""
    with open(SHIPPED_CONFIG, encoding="utf-8") as config_file:
        dispatcher = yaml.safe_load(config_file)["provider"]["submodel_dispatcher"]
    dispatcher = copy.deepcopy(dispatcher)
    dispatcher["file_system"]["root_path"] = str(tmp_path)

    original_config = ConfigManager._raw_config
    ConfigManager._raw_config = {"provider": {"submodel_dispatcher": dispatcher}}
    SubmodelServiceManager.clear_adapter_cache()
    try:
        yield dispatcher
    finally:
        ConfigManager._raw_config = original_config
        SubmodelServiceManager.clear_adapter_cache()


def test_shipped_config_selects_file_system(shipped_file_system_config):
    assert shipped_file_system_config["mode"] == "file_system"


def test_shipped_config_stores_submodels_on_file_system(shipped_file_system_config, tmp_path):
    manager = SubmodelServiceManager()
    submodel_id = uuid4()
    payload = {"catenaXId": "urn:uuid:" + str(uuid4()), "partTypeInformation": {"nameAtManufacturer": "Test part"}}

    manager.upload_twin_aspect_document(submodel_id, SEMANTIC_ID, payload)

    # Same layout as the pre-SDK Hub, so data already on existing volumes stays readable.
    expected_file = tmp_path / sha256(SEMANTIC_ID.encode()).hexdigest() / f"{submodel_id}.json"
    assert expected_file.is_file()
    assert manager.get_twin_aspect_document(submodel_id, SEMANTIC_ID) == payload

    manager.delete_twin_aspect_document(submodel_id, SEMANTIC_ID)
    assert not expected_file.exists()
