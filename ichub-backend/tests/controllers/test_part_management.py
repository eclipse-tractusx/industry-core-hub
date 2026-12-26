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
import asyncio
from unittest.mock import Mock, patch

import pytest

from controllers.fastapi.routers.provider.v1 import part_management
from tools.exceptions import NotFoundError

MANUFACTURER_ID = "BPNL00000000024R"
MANUFACTURER_PART_ID = "PART-001"


class TestGetCatalogPartDetails:
    """GET /part-management/catalog-part/{manufacturer_id}/{manufacturer_part_id}"""

    @patch.object(part_management, "part_management_service")
    def test_missing_catalog_part_is_not_found(self, mock_service):
        """A part that does not exist is answered with 404, not with a response validation error (500)."""
        mock_service.get_catalog_part_details.return_value = None

        with pytest.raises(NotFoundError) as error:
            asyncio.run(part_management.part_management_get_catalog_part_details(MANUFACTURER_ID, MANUFACTURER_PART_ID))

        assert error.value.status_code == 404
        mock_service.get_catalog_part_details.assert_called_once_with(MANUFACTURER_ID, MANUFACTURER_PART_ID)

    @patch.object(part_management, "part_management_service")
    def test_existing_catalog_part_is_returned(self, mock_service):
        """An existing part is returned as the service delivers it."""
        catalog_part = Mock()
        mock_service.get_catalog_part_details.return_value = catalog_part

        result = asyncio.run(part_management.part_management_get_catalog_part_details(MANUFACTURER_ID, MANUFACTURER_PART_ID))

        assert result is catalog_part
