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

from datetime import timedelta

import ifcopenshell
import ifcopenshell.api.pset
import ifcopenshell.api.resource
import ifcopenshell.api.root
import ifcopenshell.util.resource as subject
import test.bootstrap


class TestResourceProductivity(test.bootstrap.IFC4):
    def _init_project(self):
        self.file = ifcopenshell.file(schema="IFC4")
        ifcopenshell.api.root.create_entity(
            self.file, ifc_class="IfcProject", name="Project"
        )

    def test_get_productivity_and_parent_inheritance(self):
        self._init_project()
        parent = ifcopenshell.api.resource.add_resource(
            self.file, ifc_class="IfcCrewResource", name="Crew"
        )
        child = ifcopenshell.api.resource.add_resource(
            self.file, ifc_class="IfcLaborResource", name="Mason"
        )
        self.file.createIfcRelNests(
            GlobalId=ifcopenshell.guid.new(),
            RelatingObject=parent,
            RelatedObjects=[child],
        )

        pset = ifcopenshell.api.pset.add_pset(
            self.file, product=parent, name="EPset_Productivity"
        )
        ifcopenshell.api.pset.edit_pset(
            self.file,
            pset=pset,
            properties={
                "BaseQuantityConsumed": "PT8H",
                "BaseQuantityProducedValue": 16.0,
                "BaseQuantityProducedName": "Area",
            },
        )

        assert subject.get_productivity(child, should_inherit=False) is None
        inherited = subject.get_productivity(child, should_inherit=True)
        assert inherited is not None
        assert subject.get_parent_productivity(child) == inherited
        assert subject.get_unit_consumed(inherited) == timedelta(hours=8)
        assert subject.get_unit_consumed(None) is None
        assert subject.get_unit_consumed({}) is None
        assert subject.get_quantity_produced(inherited) == 16.0
        assert subject.get_quantity_produced(None) == 0.0
        assert subject.get_quantity_produced_name(inherited) == "Area"
        assert subject.get_quantity_produced_name(None) == ""

    def test_get_nested_resources_and_quantity(self):
        self._init_project()
        parent = ifcopenshell.api.resource.add_resource(
            self.file, ifc_class="IfcCrewResource", name="Crew"
        )
        child = ifcopenshell.api.resource.add_resource(
            self.file, ifc_class="IfcLaborResource", name="Mason"
        )
        self.file.createIfcRelNests(
            GlobalId=ifcopenshell.guid.new(),
            RelatingObject=parent,
            RelatedObjects=[child],
        )

        assert subject.get_nested_resources(parent) == [child]
        assert subject.get_nested_resources(child) == []
        assert subject.get_quantity(child) == 1.0

        qty = self.file.createIfcQuantityTime(Name="Time", TimeValue=6.5)
        child.BaseQuantity = qty
        assert subject.get_quantity(child) == 6.5

    def test_get_cost_and_parent_cost(self):
        self._init_project()
        parent = ifcopenshell.api.resource.add_resource(
            self.file, ifc_class="IfcCrewResource", name="Crew"
        )
        child = ifcopenshell.api.resource.add_resource(
            self.file, ifc_class="IfcLaborResource", name="Mason"
        )
        self.file.createIfcRelNests(
            GlobalId=ifcopenshell.guid.new(),
            RelatingObject=parent,
            RelatedObjects=[child],
        )

        assert subject.get_cost(parent) == (None, None)
        assert subject.get_parent_cost(child) == (None, None)

        unit_component = self.file.createIfcConversionBasedUnit(
            Dimensions=self.file.createIfcDimensionalExponents(0, 0, 0, 0, 0, 0, 0),
            UnitType="TIMEUNIT",
            Name="DAY",
            ConversionFactor=self.file.createIfcMeasureWithUnit(
                ValueComponent=self.file.createIfcReal(8.0),
                UnitComponent=self.file.createIfcSIUnit(
                    UnitType="TIMEUNIT", Name="SECOND"
                ),
            ),
        )
        cost_value = self.file.createIfcCostValue(
            AppliedValue=self.file.createIfcReal(250.0),
            UnitBasis=self.file.createIfcMeasureWithUnit(
                ValueComponent=self.file.createIfcReal(1.0),
                UnitComponent=unit_component,
            ),
        )
        parent.BaseCosts = [cost_value]

        assert subject.get_cost(parent) == (250.0, "DAY")
        assert subject.get_parent_cost(child) == (250.0, "DAY")
