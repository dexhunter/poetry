from __future__ import annotations

from poetry.core.packages.package import Package
from poetry.core.packages.project_package import ProjectPackage

from poetry.factory import Factory
from poetry.mixology.incompatibility import Incompatibility
from poetry.mixology.incompatibility_cause import RootCauseError
from poetry.mixology.partial_solution import PartialSolution
from poetry.mixology.term import Term


def test_unsatisfied_are_undecided_positive_terms_in_assignment_order() -> None:
    root = ProjectPackage("root", "1.0.0")
    cause = Incompatibility([Term(root.to_dependency(), False)], RootCauseError())
    solution = PartialSolution()
    solution.decide(root)
    solution.derive(Factory.create_dependency("a", ">=1.0"), True, cause)
    solution.derive(Factory.create_dependency("b", "*"), True, cause)
    solution.decide(Package("b", "1.0.0"))
    solution.derive(Factory.create_dependency("c", ">=2.0"), False, cause)
    solution.derive(Factory.create_dependency("a", "<2.0"), True, cause)

    # decided packages and packages with only negative terms are not unsatisfied
    assert [str(dep) for dep in solution.unsatisfied] == ["a (>=1.0,<2.0)"]

    solution.backtrack(1)

    # the decision of b and the derivations at level 2 are gone
    assert [str(dep) for dep in solution.unsatisfied] == ["a (>=1.0)", "b"]
