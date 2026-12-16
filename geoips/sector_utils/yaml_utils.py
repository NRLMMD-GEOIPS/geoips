# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for working with YAML sector specifications."""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.sectors.yaml


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.yaml instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def numpy_representer(dumper, data):
    """Convert NumPy scalar types to native Python types."""
    return geoips.utils.sectors.yaml.numpy_representer(dumper=dumper, data=data)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.yaml instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def area_def_to_yamldict(area_def):
    """Convert passed pyresample AreaDefinition to a valid YAML dictionary."""
    return geoips.utils.sectors.yaml.area_def_to_yamldict(area_def=area_def)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.yaml instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def area_def_to_yamlfile(area_def, out_fname):
    """Write pyresample AreaDefinition out as a valid YAML dictionary."""
    return geoips.utils.sectors.yaml.area_def_to_yamlfile(
        area_def=area_def, out_fname=out_fname
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.yaml instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def write_yamldict(yamldict, out_fname, force=False, replace_geoips_paths=False):
    """Write yamldict to out_fname.

    Parameters
    ----------
    yamldict : dict
        Dictionary to write out to YAML file
    out_fname : str
        Output filename to write YAML dict to
    force : bool, default=False
        If True, overwrite existing file.
    replace_geoips_paths: bool, default=False
        If True, replace full path with appropriate environment variable in YAML output

    Returns
    -------
    str
        Path to output file if successfully produced
    """
    return geoips.utils.sectors.yaml.write_yamldict(
        yamldict=yamldict,
        out_fname=out_fname,
        force=force,
        replace_geoips_paths=replace_geoips_paths,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.yaml instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def add_dynamic_datetime_to_yamldict(
    yaml_dict, sectorname, sector_start_datetime, sector_end_datetime
):
    """Add passed dynamic datetime info to passed YAML dictionary."""
    return geoips.utils.sectors.yaml.add_dynamic_datetime_to_yamldict(
        yaml_dict=yaml_dict,
        sectorname=sectorname,
        sector_start_datetime=sector_start_datetime,
        sector_end_datetime=sector_end_datetime,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.yaml instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def add_description_to_yamldict(
    yaml_dict, sectorname, sector_type, sector_start_datetime=None, info_dict=None
):
    """Add passed sector description information to passed YAML dictionary."""
    return geoips.utils.sectors.yaml.add_description_to_yamldict(
        yaml_dict=yaml_dict,
        sectorname=sectorname,
        sector_type=sector_type,
        sector_start_datetime=sector_start_datetime,
        info_dict=info_dict,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.yaml instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def add_sectorinfo_to_yamldict(yaml_dict, sectorname, sector_info_dict):
    """Add sector_info dictionary to YAML dictionary."""
    return geoips.utils.sectors.yaml.add_sectorinfo_to_yamldict(
        yaml_dict=yaml_dict,
        sectorname=sectorname,
        sector_info_dict=sector_info_dict,
    )


deprecation.deprecate_module(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.yaml instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
