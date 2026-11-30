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
# distributed under the License is distributed on an "AS IS" BASIS
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the
# License for the specific language govern in permissions and limitations
# under the License.
#
# SPDX-License-Identifier: Apache-2.0
#################################################################################
"""
Unit tests for TwinRepository and Twin model AAS ID handling (Issue #691).

Verifies that:
- Passing dtr_aas_id to TwinRepository.create_new correctly stores the AAS ID
  in the Twin.aas_id column rather than ignoring it and generating a random UUID.
- Passing aas_id directly is also supported and stored in Twin.aas_id.
- Twin.created_date and Twin.modified_date are properly initialized.
- Twin.dtr_aas_id getter and setter properties function as aliases for aas_id.
- When no AAS ID or global ID is provided, default UUIDs are generated.
"""

from datetime import datetime, timezone
from unittest.mock import Mock
from uuid import UUID, uuid4

import pytest
from managers.metadata_database.repositories import TwinRepository
from models.metadata_database.provider.models import Twin


class TestTwinRepository:
    """Test suite for TwinRepository methods."""

    @pytest.fixture
    def mock_session(self):
        """Mock SQLAlchemy session."""
        session = Mock()
        return session

    @pytest.fixture
    def repository(self, mock_session):
        """TwinRepository instance with mock session."""
        return TwinRepository(mock_session)

    def test_create_new_with_dtr_aas_id(self, repository, mock_session):
        """Test that dtr_aas_id is stored in Twin.aas_id (fixes #691)."""
        custom_global_id = uuid4()
        custom_dtr_aas_id = uuid4()

        twin = repository.create_new(
            global_id=custom_global_id,
            dtr_aas_id=custom_dtr_aas_id,
        )

        assert twin.global_id == custom_global_id
        assert twin.aas_id == custom_dtr_aas_id
        assert twin.dtr_aas_id == custom_dtr_aas_id
        assert twin.created_date is not None
        assert twin.modified_date is not None
        mock_session.add.assert_called_once_with(twin)

    def test_create_new_with_aas_id(self, repository, mock_session):
        """Test that aas_id is stored in Twin.aas_id."""
        custom_global_id = uuid4()
        custom_aas_id = uuid4()

        twin = repository.create_new(
            global_id=custom_global_id,
            aas_id=custom_aas_id,
        )

        assert twin.global_id == custom_global_id
        assert twin.aas_id == custom_aas_id
        assert twin.dtr_aas_id == custom_aas_id
        mock_session.add.assert_called_once_with(twin)

    def test_create_new_defaults(self, repository, mock_session):
        """Test that default UUIDs are generated when IDs are omitted."""
        twin = repository.create_new()

        assert isinstance(twin.global_id, UUID)
        assert isinstance(twin.aas_id, UUID)
        assert twin.dtr_aas_id == twin.aas_id
        assert isinstance(twin.created_date, datetime)
        assert isinstance(twin.modified_date, datetime)
        mock_session.add.assert_called_once_with(twin)

    def test_create_new_prefers_aas_id_over_dtr_aas_id(self, repository):
        """Test that explicit aas_id takes precedence if both are given."""
        aas_id = uuid4()
        dtr_aas_id = uuid4()

        twin = repository.create_new(
            aas_id=aas_id,
            dtr_aas_id=dtr_aas_id,
        )

        assert twin.aas_id == aas_id
        assert twin.dtr_aas_id == aas_id

    def test_twin_model_dtr_aas_id_property(self):
        """Test Twin model dtr_aas_id getter and setter alias."""
        initial_aas_id = uuid4()
        twin = Twin(global_id=uuid4(), aas_id=initial_aas_id)

        assert twin.dtr_aas_id == initial_aas_id

        new_aas_id = uuid4()
        twin.dtr_aas_id = new_aas_id
        assert twin.aas_id == new_aas_id
        assert twin.dtr_aas_id == new_aas_id

    def test_find_by_global_id(self, repository, mock_session):
        """Test find_by_global_id executes query on Twin.global_id."""
        target_id = uuid4()
        expected_twin = Mock(spec_set=Twin)
        mock_session.scalars.return_value.first.return_value = expected_twin

        result = repository.find_by_global_id(target_id)

        assert result == expected_twin
        mock_session.scalars.assert_called_once()

    def test_find_by_aas_id(self, repository, mock_session):
        """Test find_by_aas_id executes query on Twin.aas_id."""
        target_id = uuid4()
        expected_twin = Mock(spec_set=Twin)
        mock_session.scalars.return_value.first.return_value = expected_twin

        result = repository.find_by_aas_id(target_id)

        assert result == expected_twin
        mock_session.scalars.assert_called_once()
