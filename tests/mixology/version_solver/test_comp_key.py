from __future__ import annotations

from typing import TYPE_CHECKING

from poetry.factory import Factory
from poetry.mixology.version_solver import VersionSolver
from tests.mixology.helpers import add_to_repo


if TYPE_CHECKING:
    from poetry.core.packages.project_package import ProjectPackage

    from poetry.repositories import Repository
    from tests.mixology.version_solver.conftest import Provider


def test_comp_key_for_unsatisfied_equals_cached_comp_key(
    root: ProjectPackage, provider: Provider, repo: Repository
) -> None:
    add_to_repo(repo, "foo", "1.0.0")
    add_to_repo(repo, "foo", "2.0.0")
    add_to_repo(repo, "bar", "1.0.0")
    solver = VersionSolver(root, provider)

    foo = Factory.create_dependency("foo", "*")
    # equal to foo, but a different object
    foo_copy = Factory.create_dependency("foo", "*")
    # same package as foo, but a different constraint (and a different key
    # because the number of matching versions differs)
    foo_narrow = Factory.create_dependency("foo", ">=2.0.0")
    bar = Factory.create_dependency("bar", "*")

    assert solver._get_comp_key_cached(foo) != solver._get_comp_key_cached(foo_narrow)

    # the same object again, an equal object, another object of the same package,
    # a previous object again: the key is always the key of the given dependency
    for dependency in (foo, foo, foo_copy, foo_narrow, foo, bar, foo_narrow, foo_copy):
        assert solver._get_comp_key_for_unsatisfied(
            dependency
        ) == solver._get_comp_key_cached(dependency)


def test_comp_key_for_unsatisfied_reuses_key_of_same_object(
    root: ProjectPackage, provider: Provider, repo: Repository
) -> None:
    add_to_repo(repo, "foo", "1.0.0")
    solver = VersionSolver(root, provider)

    foo = Factory.create_dependency("foo", "*")
    foo_copy = Factory.create_dependency("foo", "*")

    key = solver._get_comp_key_for_unsatisfied(foo)
    info = solver._get_comp_key_cached.cache_info()
    assert info.misses == 1

    # the same object is served without consulting the equality-based cache
    # (which would compare the dependencies with Dependency.__eq__)
    for _ in range(3):
        assert solver._get_comp_key_for_unsatisfied(foo) == key
    assert solver._get_comp_key_cached.cache_info() == info

    # an equal but different object is looked up in the equality-based cache
    assert solver._get_comp_key_for_unsatisfied(foo_copy) == key
    assert solver._get_comp_key_cached.cache_info().hits == info.hits + 1
    assert solver._get_comp_key_cached.cache_info().misses == info.misses
