## Abstract

The GeoIPS code base in the v1 major version family has accumulated a large number of utility/helper functions spread across several modules in a disorganized fashion. Additionally, during the v1.20.0 release process, discussion was raised on the inclusion of a new utilities submodule being added in an unexpected location, and with that the lack of existing standards or conventions for such. With the [deprecation specification](deprecation-spec.md) in place, providing a pathway and deprecation lifecycle for relocated/renamed functions and constants, a refactor of GeoIPS's utils can now take place, providing a more organized collection, as this specification aims to lay out.

---

## Table of Contents

[toc]

## 1. Scope

This specification includes recommendations for how the core GeoIPS library ought to organize its utility and helper functions, particularly the structure of the modules and submodules that contain them. This is meant to guide both the refactor of all existing utils as well as any additions in the v2.0.0 release and beyond. This specification is *not* intended to apply to GeoIPS plugin packages, nor does it make any recommendations in one direction or the other in regards to the prospective refactor of core GeoIPS to move all or most plugins to separate plugin packages (leaving the core package as simply the base framework for plugins and workflows), though it does aim to alleviate future developer burden should such an effort be undertaken.

---

## 2. Normative Language & Terminology

### 2.1 RFC 2119 Keywords

The keywords **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in BCP 14, [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174), when, and only when, they appear in all capitals. **MUST** and **MUST NOT** are absolute. **SHOULD** and **SHOULD NOT** permit exceptions, and this document MUST state or link the consequence of an exception. **MAY** marks optional behavior, and this document MUST define how implementations that take the option interoperate with those that do not. The keywords **SHALL**, **SHALL NOT**,**REQUIRED**, **RECOMMENDED**, **NOT RECOMMENDED**, and **OPTIONAL** are not used.

---

## 3. State of Utils in v1.20.0

The utility/helper functions in v1.20.0 currently exist across 8 top-level modules (1 single python file, 7 directories), with 8 submodules (5 single python files, 3 directories) within `utils`, as shown in the following file tree (where non-utils files have been omitted):

```
geoips/
├── data_manipulations/
|   ├── conversions.py
|   ├── corrections.py
|   ├── info.py
|   └── merge.py
├── dev/
|   ├── output_config.py  # Comments state this as already deprecated
|   └── product.py  # Comments state this as already deprecated
├── filenames/
|   ├── base_paths.py  # All contents are already deprecated
|   └── duplicate_files.py
├── image_utils/
|   ├── colormap_utils.py
|   ├── maps.py
|   └── mpl_utils.py
├── sector_utils/
|   ├── estimate_area_extent.py
|   ├── overpass_predictor.py
|   ├── projections.py
|   ├── tc_tracks.py
|   ├── tc_tracks_database.py
|   ├── utils.py
|   └── yaml_utils.py
├── utils/
|   ├── coverage_checkers/
|   |   └── __init__.py  # Contains a function defintion
|   ├── memusg/
|   |   ├── boxplots.py
|   |   ├── dataframe_utils.py
|   |   ├── memtrack.sh
|   |   ├── memusg_tracker.py
|   |   └── plot_json_files.py
|   ├── types/
|   |   ├── converter_registry.py
|   |   ├── converters.py
|   |   ├── datatree_converters.py
|   |   ├── datatree_ditto.py
|   |   ├── datatree_helpers.py
|   |   ├── family_conversions.py
|   |   ├── obp_conduits.py
|   |   ├── partial_lexeme.py  # Near-duplicate of now separate package, lexeme-type
|   |   ├── script_datatree.py
|   |   ├── tokenization.py
|   |   └── yaml_plugin_callable.py
|   ├── cache_files.py
|   ├── composite.py
|   ├── context_managers.py
|   ├── decorators.py
|   └── file_utils.py
├── xarray_utils/
|   ├── coords.py
|   ├── data.py
|   ├── time.py
|   └── xr_to_dtree.py
└── geoips_utils.py
```

The current (emergent, if not intended) approach appears to follow four different top-level organizational paradigms:
- specifically named modules (e.g., `data_manipulations`, `filenames`)
- modules named after the pattern `ENTITY_utils` (e.g., `sector_utils`, `image_utils`, `xarray_utils`)
- submodules within a top-level `utils`
- a top-level `geoips_utils` module
(This sets aside the special case of `dev/`, which has generally been used as a temporary location for primarily developer-facing miscelaneous code.) Such a multifarious approach makes it challenging for a developer of new utility code to decide the most appropriate location, and has led to conceptually similar code (e.g., helpers related to timestamps or geographic coordinate operations) existing in multiple locations. Additionally, there are numerous instances of fully-qualified paths containing more than one "utils" reference (an unsightly redundancy); for example, to import the `save_image` function (a utility function handling matplotlib figures), one must (in v1.20.0) use `from geoips.image_utils.mpl_utils import save_image`.

---

## 4. Utils Conventions

To resolve the issues identified in Section 3, the following conventions, some existing at the level of requirements and others recommendations, are put forward for the organization of utils within GeoIPS as of v2.0.0 (and beyond):

- 0) When the following conventions are insufficent to determine the proper location for a new utility among multiple competing options for such, this specification SHOULD be updated with a new convention or conventions to resolve the ambiguity.
- 1) All utility/helper functions and reference objects (e.g., definition `dict`s and `str`s) MUST be located within the `utils` module
- 2) All submodules (at any level of depth) within the `utils` module MUST NOT contain "utils" in their names.
- 3) `__init__.py` files MUST be reserved for import and namespace management (e.g, `__all__` definitions) or be left empty (except for required header components); they MUST NOT contain function definitions.
    - 3a) Any function definitions currently existing in an `ENTITY/__init__.py` file SHOULD be relocated to another Python file within the `ENTITY/` subdirectory, or if none exists, that sole `ENTITY/__init__.py` SHOULD be renamed to a non-dunder filename (e.g., `ENTITY.py`) (alternate name choices are permitted, so long as other conventions are followed).
    - 3b) Utilities expected to be commonly used SHOULD be exposed on the top-most namespace, e.g. `utils.images` rather than just `utils.images.colormaps` (if not, then developers will need to use longer import statements, and such utilities may have slightly reduced discoverability); defining `__all__` in `__init__.py` files is preferred over marking imports from submodules with `noqa`.
- 4) No restrictions are placed on file organization or directory nesting depth, but developers SHOULD keep all non-private functions available for importing at no more than two levels of depth within `utils` (e.g., `from geoips.utils.SUBMODULE import ENTITY` or `from geoips.utils.SUBMODULE.SUBSUBMODULE import ENTITY`, not `from geoips.utils.SUBMODULE.SUBSUBMODULE.SUBSUBSUBMODULE import ENTITY`); if not, import statements would become unnecessarily unwieldy.
- 5) Submodules of `utils` (either files or directories, and at any level of depth) named after a *countable* noun SHOULD use the plural form (e.g., `paths.py` over `path.py`, `sectors/` over `sector/`) for consistency with existing module names, unless refering to a particular Python class or instance thereof (e.g., `datatree.py` can be used over `datatrees.py`).
    - 5a) Names are not required to be based on a countable noun; uncountable nouns and other parts of speech are fully allowed (e.g., `composite.py`, `scripting/`).
    - 5b) When a noun can be used in either a countable or uncountable manner (e.g., "time"), it is left to the developer to choose which context is most appropriate.
- 6) Private utilities (e.g., helper functions for helper functions that are not themselves intended to be used in workflow- or plugin-level code, or mixin classes), MAY be included in "private submodules" (e.g., those begining with a single underscore); utilities intended to be imported directly outside of the `utils` module MUST NOT be included in such.
- 7) When utilities are specific to a single particular plugin kind, the submodule containing such utilities SHOULD be named according to the plural form of that plugin kind (e.g., `coverage_checkers.py`). Likewise, when specific to a small subset of plugin kinds, a simple name applicable to that subset as a group SHOULD be used (e.g., `sectors/`, `images/`). This both aids discoverability and would benefit any future refactoring effort moving plugin implementations outside of core GeoIPS into separate plugin packages.
    - 7a) If a utility is later found to be used *outside* of such a scope, or is determined upon review to be more broadly applicable, it SHOULD be moved outside of the specific submodule to a more general one.
- 8) Prefer placing utilities in submodules with descriptive names that lend themselves to discoverability (e.g., a context manager for managing optional package imports should be placed in a submodule like `packages.py` rather than `context_managers.py`)

---

## 5. Migration and Deprecation

As described in the [deprecation specification](deprecation-spec.md), backwards compatibility is a priority for core GeoIPS, and immediate adherance to all the conventions laid out in Section 4 would constitute an unacceptable breaking change. Therefore, any utilities needing to be renamed or relocated to conform to this specification's conventions MUST implement a deprecated alias at its old location in the API as a part of the migration. The deprecation message string MUST reference the new location in the API as a part of the "Replacement" field. If the API location does *not* change (e.g., if `coverage_checkers/__init__.py` is moved to `coverage_checkers.py`), no deprecations are required, as no breaking changes will have occured.

The following are two recommended patterns for implementing deprecated aliases, one for functions and the other for object instances:

*Functions*:

```python
@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.colormaps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def set_matplotlib_colors_rgb():
    """
    Create matplotlib Colors parameters dictionary.

    For rgb imagery, we require no color information (it is entirely
    specified by the RGB(A) arrays).

    Returns
    -------
    mpl_colors_info : dict
        Specifies matplotlib Colors parameters for use in both plotting
        and colorbar generation. For RGBA arrays, all fields are "None".
    """
    return geoips.utils.images.colormaps.set_matplotlib_colors_rgb()
```

Note that the docstring is preserved and duplicated, but as described in the deprecation spec, it does not mention the deprecation, as that is inserted by the `@deprecation.deprecate_callable()` decorator.

*Instances*:

```python
projections_avail = deprecation.deprecate_instance(
    geoips.utils.sectors.projections.projectsion_avail,
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)
```

---

## 6. Preliminary v2.0.0 Target

Applying the conventions in Section 4 upon the existing utils outlined in Section 3, with the addition of some example utils added as a part as a part of the OBP finalization effort for v2.0.0, while still preserving as much of the prior structure as is feasible, our targetted organization of `utils` in core GeoIPS is expected to be more or less the following:

(Note that files containing no "kept" functions, but only deprecated aliases, are omitted.)

```
geoips/utils/
├── images/
|   ├── colormaps.py
|   ├── maps.py
|   └── matplotlib.py
├── memusg/ 
|   ├── boxplots.py
|   ├── dataframes.py
|   ├── memtrack.sh
|   ├── memusg_tracker.py
|   └── plot_json_files.py
├── scripting/  # Likely to change
|   ├── _shared.py
|   ├── default.py
|   └── script_tree.py
├── sectors/
|   ├── backgrounds.py
|   ├── estimate_area_extent.py
|   ├── general.py
|   ├── overpass_predictor.py
|   ├── projections.py
|   ├── tc_tracks_database.py
|   ├── tc_tracks.py
|   ├── xarray_sectoring.py
|   └── yaml.py
├── types/
|   ├── alias_path.py  # Added with invocations refactor
|   ├── aliases.py  # Added with invocations refactor
|   ├── annotations.py  # Added with invocations refactor
|   ├── converter_registry.py
|   ├── converters.py
|   ├── datatree_converters.py  # May be renamed to dataset_converters, given contents
|   ├── datatree_ditto.py
|   ├── family_conversions.py  # Pending removal with invocations refactor
|   ├── obp_conduits.py  # Pending removal with invocations refactor
|   ├── retention_policies.py
|   ├── tokenization.py
|   └── yaml_plugin_callable.py
├── xarray_accessors/
|   ├── _shared.py
|   ├── dataarray.py
|   ├── dataset.py
|   └── datatree.py
├── cache_files.py
├── cmd.py
├── composite.py
├── corrections.py
├── coverage_checkers.py
├── generic.py
├── metadata.py
├── numeric.py
├── packages.py
├── paths.py
├── signatures.py
├── time.py
└── units.py
```
