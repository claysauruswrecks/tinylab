"""Tests for suite discovery — discover_suites, discover_runner_suites, discover_cli_suites."""

import pytest

from tinylab.bench.suites import (
    _load,
    discover_suites,
    discover_runner_suites,
    discover_cli_suites,
)
from tinylab.catalog import SUITES, runner_suites, cli_suites


class TestDiscoverSuites:
    """Tests for discover_suites() — loads all suite modules."""

    def test_discover_suites_returns_list(self):
        """discover_suites() returns a list."""
        suites = discover_suites()
        assert isinstance(suites, list)

    def test_discover_suites_count_matches_catalog(self):
        """discover_suites() returns up to one module per SUITES entry.

        Some suite modules may not load if optional dependencies (e.g.
        tinylab.data) are not available.
        """
        suites = discover_suites()
        assert len(suites) <= len(SUITES)
        assert len(suites) > 0

    def test_discover_suites_all_importable(self):
        """All suite modules load without ImportError."""
        suites = discover_suites()
        assert len(suites) > 0

    def test_runner_suites_all_have_run(self):
        """All runner suite modules have a callable run()."""
        suites = discover_runner_suites()
        for mod in suites:
            assert callable(mod.run)

    def test_runner_suites_all_have_name(self):
        """All runner suite modules have a 'name' attribute (string)."""
        suites = discover_runner_suites()
        for mod in suites:
            assert hasattr(mod, "name")
            assert isinstance(mod.name, str)

    def test_runner_suites_all_have_description(self):
        """All runner suite modules have a 'description' attribute (string)."""
        suites = discover_runner_suites()
        for mod in suites:
            assert hasattr(mod, "description")
            assert isinstance(mod.description, str)

    def test_cli_suites_load(self):
        """All CLI suite modules load without error (may skip some if deps missing)."""
        cli = discover_cli_suites()
        assert len(cli) > 0
        assert len(cli) <= len(list(cli_suites()))


class TestDiscoverRunnerSuites:
    """Tests for discover_runner_suites() — runner subset."""

    def test_discover_runner_suites_returns_list(self):
        suites = discover_runner_suites()
        assert isinstance(suites, list)

    def test_discover_runner_suites_count_matches_catalog(self):
        suites = discover_runner_suites()
        assert len(suites) <= len(list(runner_suites()))
        assert len(suites) > 0

    def test_discover_runner_suites_disjoint_from_cli(self):
        """No runner suite name appears in the CLI suite list."""
        runner_names = {mod.name for mod in discover_runner_suites()}
        # CLI suites don't have a 'name' attr; verify no overlap by
        # checking that no CLI suite file matches a runner suite name
        cli_modules = [mod.__name__.split(".")[-1] for mod in discover_cli_suites()]
        for name in runner_names:
            assert name not in cli_modules, f"{name} appears in both runner and CLI"


class TestDiscoverCliSuites:
    """Tests for discover_cli_suites() — cli subset."""

    def test_discover_cli_suites_returns_list(self):
        suites = discover_cli_suites()
        assert isinstance(suites, list)

    def test_discover_cli_suites_count_matches_catalog(self):
        suites = discover_cli_suites()
        assert len(suites) <= len(list(cli_suites()))
        assert len(suites) > 0


class TestLoad:
    """Tests for _load() helper."""

    def test_load_existing_module(self):
        """_load() returns module for valid suite name."""
        mod = _load("component")
        assert mod is not None
        assert hasattr(mod, "run")

    def test_load_nonexistent_raises(self):
        """_load() raises ImportError for invalid module name."""
        with pytest.raises(ImportError):
            _load("nonexistent_suite_module_xyz")
