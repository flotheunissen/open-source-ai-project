"""Check layout detection using only temporary repositories."""

import pytest

from repopilot.analyzer import analyze_repository


def statuses(root):
    return {item.key: item.status for item in analyze_repository(root).findings}


@pytest.mark.parametrize("filename", ["README.md", "README.rst", "README"])
def test_readme_variants(tmp_path, filename):
    (tmp_path / filename).touch()
    assert statuses(tmp_path)["readme"] == "pass"


@pytest.mark.parametrize("filename", ["LICENSE", "LICENSE.md", "LICENSE.txt"])
def test_license_variants(tmp_path, filename):
    (tmp_path / filename).touch()
    assert statuses(tmp_path)["license"] == "pass"


def test_checks_are_relative_to_selected_directory(tmp_path):
    package = tmp_path / "packages" / "example project"
    (package / ".github" / "workflows").mkdir(parents=True)
    (package / "README.rst").touch()
    (package / "pytest.ini").touch()
    (package / "docs").mkdir()

    parent = statuses(tmp_path)
    child = statuses(package)
    for key in ("readme", "tests", "ci", "examples"):
        assert parent[key] == "needs-attention"
        assert child[key] == "pass"


def test_workflows_must_be_a_directory(tmp_path):
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github" / "workflows").touch()
    assert statuses(tmp_path)["ci"] == "needs-attention"


@pytest.mark.parametrize("create_file", [False, True], ids=["missing", "file"])
def test_invalid_repository_path(tmp_path, create_file):
    path = tmp_path / "project"
    if create_file:
        path.touch()
    with pytest.raises(ValueError, match="Not a directory"):
        analyze_repository(path)
