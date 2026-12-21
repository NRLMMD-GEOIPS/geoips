# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit tests for geoips.utils.cache_files."""

import os
import yaml
import json

from geoips.utils.cache_files import (
    source_modified,
    create_cached_json_from_yaml,
    get_cached_json,
)


def test_source_modified(tmp_path):
    """Test the source_modified function.

    Create a temporary source and destination file, then test that source_modified
    returns True if the source file is newer than the destination file, and False
    otherwise. This will also test the case where the destination file does not exist.
    """
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()

    # Create a temporary source and destination file
    source = f"{tmp_path}/geoips_test_source.txt"
    dest = f"{cache_dir}/test_dest.txt"

    with open(source, "w") as f:
        f.write("This is a test.")

    # Test that source_modified returns True if the destination file does not exist.
    assert source_modified(source, dest)

    with open(dest, "w") as f:
        f.write("This is a test.")

    # Test that source_modified returns True if the source file is newer
    os.utime(source, (os.path.getatime(source), os.path.getmtime(source) + 1))
    assert source_modified(source, dest)

    # Test that source_modified returns False if the destination file is newer
    os.utime(dest, (os.path.getatime(dest), os.path.getmtime(dest) + 1))
    assert not source_modified(source, dest)


def test_create_cached_json_from_yaml(tmp_path):
    """Test the create_cached_json_from_yaml function.

    This will create a temporary YAML file, then call create_cached_json_from_yaml on
    it. This will read the YAML file write the data to a JSON file in `cache_dir`. The
    test just ensures that the JSON file was created and contains the correct data.
    """
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()

    # Create a temporary YAML file
    yaml_file = f"{tmp_path}/test.yaml"
    with open(yaml_file, "w") as f:
        yaml.dump({"key": "value"}, f)

    # Create the cached JSON file
    json_file = create_cached_json_from_yaml(yaml_file, cache_dir=str(cache_dir))

    # Check that the JSON file was created and contains the correct data
    assert os.path.exists(json_file)
    with open(json_file, "r") as f:
        data = json.load(f)
        assert data == {"key": "value"}


def test_get_cached_json(tmp_path):
    """Test the get_cached_json function.

    Write a YAML file, then call get_cached_json on it. This will read the YAML file,
    write it to a JSON file in `cache_dir`, read the JSON file and return the data, then
    compare the new data to the original YAML data.
    """
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()

    # Create a temporary YAML file
    yaml_file = f"{tmp_path}/test.yaml"
    with open(yaml_file, "w") as f:
        yaml.dump({"key": "value"}, f)

    # Get the cached JSON file
    data = get_cached_json(yaml_file, cache_dir=str(cache_dir))
    assert data == {"key": "value"}
