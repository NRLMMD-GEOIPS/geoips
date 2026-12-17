# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Print the CI dependency overrides of a geoips branch as shell exports.

Reads .github/ci-dependencies.yaml (only the entry of the given branch) and
.github/ci-disabled-repos.yaml with the same rules as geoips_ci's reusable-ci.yaml,
and prints REPO_BRANCHES ("repo=ref ..."), TEST_DATA_BRANCHES ("dataset=ref ..."),
PIP_OVERRIDES (one requirement per line) and DISABLED_REPOS ("repo repo ...") as
export lines. The overrides in effect are
listed on stderr. Exits 1 if either file is invalid.

Usage:
    overrides=$(python ci-overrides-env.py <geoips repo dir> <branch>) || exit 1
    eval "$overrides"
"""

import os
import re
import shlex
import sys

import yaml


def _load(path, errors):
    """Return the parsed YAML file at *path*, {} if missing or a symlink."""
    if not os.path.isfile(path) or os.path.islink(path):
        return {}
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError as exc:
        errors.append(f"{path}: not valid YAML: {exc}")
        return {}


def read_dependencies(path, branch, errors):
    """Return (python requirements, {repo: ref}, {dataset: ref}) for *branch*."""
    data = _load(path, errors)
    if not isinstance(data, dict):
        errors.append(
            f"{path}: must map branch names to 'python', 'repos' and/or 'test_data'"
        )
        return [], {}, {}
    data = data.get(branch) or {}
    if not isinstance(data, dict):
        errors.append(
            f"{path}: {branch}: must be a mapping with 'python', 'repos'"
            " and/or 'test_data'"
        )
        return [], {}, {}
    for key in sorted(set(data) - {"python", "repos", "test_data"}):
        errors.append(
            f"{path}: {branch}: unknown key '{key}'"
            " (only 'python', 'repos' and 'test_data')"
        )

    python = data.get("python") or []
    if not isinstance(python, list):
        errors.append(f"{path}: {branch}: 'python' must be a list of pip requirements")
        python = []
    for req in python:
        if not isinstance(req, str) or not req.strip() or "\n" in req or "\r" in req:
            errors.append(f"python: {req!r} is not a single-line pip requirement")
        elif req.strip().startswith("-"):
            errors.append(f"python: {req!r}: pip options are not supported")
    python = [r.strip() for r in python if isinstance(r, str)]

    repos = data.get("repos") or {}
    if not isinstance(repos, dict):
        errors.append(
            f"{path}: {branch}: 'repos' must map repo names to a branch, tag or commit"
        )
        repos = {}
    for name, ref in repos.items():
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", name):
            errors.append(f"repos: {name!r} is not a repository name")
        if not isinstance(ref, str):
            errors.append(f"repos: {name}: quote the ref ({ref!r} is not a string)")
        elif (
            not re.fullmatch(
                r"(?:[A-Za-z0-9][A-Za-z0-9-]{0,38}:)?[A-Za-z0-9_][A-Za-z0-9._/-]*", ref
            )
            or ".." in ref
        ):
            errors.append(
                f"repos: {name}: {ref!r} is not a branch, tag or commit, or owner:ref"
            )

    test_data = data.get("test_data") or {}
    if not isinstance(test_data, dict):
        errors.append(
            f"{path}: {branch}: 'test_data' must map test dataset names to a branch,"
            " tag or commit"
        )
        test_data = {}
    for name, ref in test_data.items():
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", name):
            errors.append(f"test_data: {name!r} is not a test dataset name")
        if not isinstance(ref, str):
            errors.append(f"test_data: {name}: quote the ref ({ref!r} is not a string)")
        elif not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._/-]*", ref) or ".." in ref:
            errors.append(f"test_data: {name}: {ref!r} is not a branch, tag or commit")
    return python, repos, test_data


def read_disabled(path, errors):
    """Return the repo names in *path* (repo name -> reason, for every branch)."""
    data = _load(path, errors)
    if not isinstance(data, dict):
        errors.append(f"{path}: must map repo names to the reason they are disabled")
        return []
    for name, reason in data.items():
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", name):
            errors.append(f"{path}: {name!r} is not a repository name")
        if not isinstance(reason, str) or not reason.strip():
            errors.append(f"{path}: {name}: give the reason it is disabled")
    return list(data)


def main():
    """Print the export lines for the repo in argv[1] at branch argv[2]."""
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    repo_dir, branch = sys.argv[1:]
    github = os.path.join(repo_dir, ".github")
    errors = []
    python, repos, test_data = read_dependencies(
        os.path.join(github, "ci-dependencies.yaml"), branch, errors
    )
    disabled = read_disabled(os.path.join(github, "ci-disabled-repos.yaml"), errors)
    if errors:
        for e in errors:
            print(f"ERROR: CI overrides: {e}", file=sys.stderr)
        sys.exit(1)

    lines = [f"python: {r}" for r in python]
    lines += [f"repo: {n} at {r}" for n, r in repos.items()]
    lines += [f"test data: {n} at {r}" for n, r in test_data.items()]
    lines += [f"disabled: {n}" for n in disabled]
    print(f"CI overrides for geoips branch {branch}:", file=sys.stderr)
    print("\n".join("  " + x for x in lines) or "  (none)", file=sys.stderr)

    exports = {
        "REPO_BRANCHES": " ".join(f"{n}={r}" for n, r in repos.items()),
        "TEST_DATA_BRANCHES": " ".join(f"{n}={r}" for n, r in test_data.items()),
        "PIP_OVERRIDES": "\n".join(python),
        "DISABLED_REPOS": " ".join(disabled),
    }
    for key, value in exports.items():
        print(f"export {key}={shlex.quote(value)}")


if __name__ == "__main__":
    main()
