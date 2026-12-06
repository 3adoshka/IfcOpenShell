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

import ifcopenshell
import ifcopenshell.util.constraint as subject
import test.bootstrap


class TestConstraint(test.bootstrap.IFC4):
    def test_get_constraints_and_constrained_elements(self):
        model = ifcopenshell.file()
        wall = model.create_entity("IfcWall")
        objective = model.create_entity(
            "IfcObjective", ConstraintGrade="HARD", ObjectiveQualifier="CODECOMPLIANCE"
        )
        model.create_entity(
            "IfcRelAssociatesConstraint",
            RelatedObjects=[wall],
            RelatingConstraint=objective,
        )

        assert subject.get_constraints(wall) == [objective]
        assert subject.get_constrained_elements(objective) == {wall}

    def test_get_metrics_and_reference_path(self):
        model = ifcopenshell.file()
        wall = model.create_entity("IfcWall")
        inner_ref = model.create_entity(
            "IfcReference", AttributeIdentifier="NominalValue"
        )
        outer_ref = model.create_entity(
            "IfcReference", AttributeIdentifier="OverallWidth", InnerReference=inner_ref
        )
        metric = model.create_entity(
            "IfcMetric",
            ConstraintGrade="HARD",
            Benchmark="EQUALTO",
            ReferencePath=outer_ref,
        )
        objective = model.create_entity(
            "IfcObjective",
            ConstraintGrade="HARD",
            ObjectiveQualifier="CODECOMPLIANCE",
            BenchmarkValues=[metric],
        )
        model.create_entity(
            "IfcRelAssociatesConstraint",
            RelatedObjects=[wall],
            RelatingConstraint=objective,
        )

        assert subject.get_metrics(objective) == [metric]
        assert subject.get_metrics(metric) == []
        assert subject.get_metric_reference(metric, is_deep=False) == "OverallWidth"
        assert (
            subject.get_metric_reference(metric, is_deep=True)
            == "OverallWidth.NominalValue"
        )
        assert subject.is_hard_constraint(metric) is True
        assert subject.is_attribute_locked(wall, "OverallWidth.NominalValue") is True
        assert subject.is_attribute_locked(wall, "Name") is False
