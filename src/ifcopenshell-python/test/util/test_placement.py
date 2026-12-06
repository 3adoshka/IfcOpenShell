# IfcOpenShell - IFC toolkit and geometry engine
# Copyright (C) 2026 Dion Moult <dion@thinkmoult.com>
#
# This file is part of IfcOpenShell.
#
# IfcOpenShell is free software: you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# IfcOpenShell is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with IfcOpenShell.  If not, see <http://www.gnu.org/licenses/>.

import numpy as np
import pytest

import ifcopenshell
import ifcopenshell.api.root
import ifcopenshell.util.placement as subject
import test.bootstrap


class TestPlacement(test.bootstrap.IFC4):
    def test_a2p_and_rotation(self):
        mat = subject.a2p([1.0, 2.0, 3.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0])
        assert np.allclose(mat[:3, :3], np.eye(3))
        assert np.allclose(mat[:3, 3], [1.0, 2.0, 3.0])

        rot_z = subject.rotation(90.0, "Z", is_degrees=True)
        assert np.allclose(
            rot_z[:3, :3], [[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]
        )

        rot_x = subject.rotation(np.pi / 2, "X", is_degrees=False)
        assert np.allclose(
            rot_x[:3, :3], [[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]]
        )

        rot_y = subject.rotation(90.0, "Y", is_degrees=True)
        assert np.allclose(
            rot_y[:3, :3], [[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]]
        )

        with pytest.raises(ValueError):
            subject.rotation(45.0, "W")

    def test_get_placement_and_storey_elevation(self):
        self.file = ifcopenshell.file(schema="IFC4")
        ifcopenshell.api.root.create_entity(
            self.file, ifc_class="IfcProject", name="Project"
        )
        storey = ifcopenshell.api.root.create_entity(
            self.file, ifc_class="IfcBuildingStorey", name="Level 1"
        )

        assert np.allclose(subject.get_placement(None), np.eye(4))
        assert subject.get_storey_elevation(storey) == 0.0

        storey.Elevation = 3.5
        assert subject.get_storey_elevation(storey) == 3.5

        origin = self.file.createIfcCartesianPoint((0.0, 0.0, 4.25))
        axis2placement = self.file.createIfcAxis2Placement3D(origin)
        storey.ObjectPlacement = self.file.createIfcLocalPlacement(None, axis2placement)

        assert np.isclose(subject.get_storey_elevation(storey), 4.25)
        assert np.allclose(
            subject.get_placement(storey.ObjectPlacement)[:3, 3], [0.0, 0.0, 4.25]
        )

    def test_get_mappeditem_transformation(self):
        self.file = ifcopenshell.file(schema="IFC4")
        source_origin = self.file.createIfcAxis2Placement3D(
            self.file.createIfcCartesianPoint((1.0, 0.0, 0.0))
        )
        rep_map = self.file.createIfcRepresentationMap(MappingOrigin=source_origin)
        target = self.file.createIfcCartesianTransformationOperator3D(
            LocalOrigin=self.file.createIfcCartesianPoint((0.0, 2.0, 0.0)),
            Scale=2.0,
        )
        mapped_item = self.file.createIfcMappedItem(
            MappingSource=rep_map, MappingTarget=target
        )

        expected = subject.get_placement(target) @ subject.get_placement(source_origin)
        assert np.allclose(subject.get_mappeditem_transformation(mapped_item), expected)
