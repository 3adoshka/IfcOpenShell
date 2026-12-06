# IfcPatch - IFC patching utility
# Copyright (C) 2026 Dion Moult <dion@thinkmoult.com>
#
# This file is part of IfcPatch.
#
# IfcPatch is free software: you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# IfcPatch is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with IfcOpenShell.  If not, see <http://www.gnu.org/licenses/>.

import pytest

import ifcopenshell
import ifcopenshell.api.root
import ifcopenshell.api.unit
import ifcpatch
import test.bootstrap


class TestResetAbsoluteCoordinates(test.bootstrap.IFC4):
    def test_manual_offset_shifts_far_points_and_keeps_near_points(self):
        model = ifcopenshell.file()
        ifcopenshell.api.root.create_entity(model, ifc_class="IfcProject")
        ifcopenshell.api.unit.assign_unit(model)

        near_pt = model.create_entity(
            "IfcCartesianPoint", Coordinates=(10.0, 20.0, 5.0)
        )
        far_pt = model.create_entity(
            "IfcCartesianPoint", Coordinates=(500500.0, 2500250.0, 100.0)
        )

        patched = ifcpatch.execute(
            {
                "input": "input.ifc",
                "file": model,
                "recipe": "ResetAbsoluteCoordinates",
                "arguments": ["Both", False, 1000.0, -500000.0, -2500000.0, 0.0],
            }
        )

        assert model.by_id(near_pt.id()).Coordinates == pytest.approx((10.0, 20.0, 5.0))
        assert patched.by_id(far_pt.id()).Coordinates == pytest.approx(
            (500.0, 250.0, 100.0)
        )

    def test_mode_placement_only_shifts_placement_points(self):
        model = ifcopenshell.file()
        ifcopenshell.api.root.create_entity(model, ifc_class="IfcProject")
        ifcopenshell.api.unit.assign_unit(model)

        placement_pt = model.create_entity(
            "IfcCartesianPoint", Coordinates=(500500.0, 2500250.0, 0.0)
        )
        axis2d = model.create_entity("IfcAxis2Placement3D", Location=placement_pt)
        model.create_entity("IfcLocalPlacement", RelativePlacement=axis2d)

        geom_pt = model.create_entity(
            "IfcCartesianPoint", Coordinates=(500500.0, 2500250.0, 0.0)
        )

        patched = ifcpatch.execute(
            {
                "input": "input.ifc",
                "file": model,
                "recipe": "ResetAbsoluteCoordinates",
                "arguments": ["Placement", False, 1000.0, -500000.0, -2500000.0, 0.0],
            }
        )

        assert patched.by_id(placement_pt.id()).Coordinates == pytest.approx(
            (500.0, 250.0, 0.0)
        )
        assert patched.by_id(geom_pt.id()).Coordinates == pytest.approx(
            (500500.0, 2500250.0, 0.0)
        )
