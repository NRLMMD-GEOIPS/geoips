# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Interpolators interface class."""

import xarray as xr

from geoips.interfaces.class_based_plugin import BaseClassPlugin
from geoips.interfaces.base import BaseClassInterface
from geoips.utils.types.obp_conduits import iter_reader_datasets


class BaseInterpolatorPlugin(BaseClassPlugin, abstract=True):
    """Base class for GeoIPS interpolator plugins."""

    data_tree = False

    def _multi_source_groups(self, data, kwargs):
        """Group requested variables by their source reader child dataset."""
        variables = kwargs.get("variables")
        if isinstance(variables, dict):
            variables = [v for vals in variables.values() for v in vals]
        if not isinstance(variables, list):
            return None
        for child in data.children.values():
            pkind = (
                str(child.ds.attrs.get("plugin_kind", ""))
                if child.ds is not None
                else ""
            )
            if pkind != "reader":
                continue
            datasets = iter_reader_datasets(child)
            if len(datasets) < 2:
                continue
            groups = []
            for varname in variables:
                if varname in ("latitude", "longitude"):
                    continue
                source = next(
                    (ds for _, ds in datasets if varname in ds.variables), None
                )
                if source is None:
                    continue
                if groups and groups[-1][0] is source:
                    groups[-1][1].append(varname)
                else:
                    groups.append((source, [varname]))
            if len(groups) > 1:
                return groups
        return None

    def _invoke(self, data=None, *args, _obp_initiated=False, **kwargs):
        """Interpolate variables from each source dataset when needed."""
        if _obp_initiated and isinstance(data, xr.DataTree):
            groups = self._multi_source_groups(data, kwargs)
            if groups:
                extracted = self._extract_child_kwargs(data, dict(kwargs))
                area_def = extracted.get("area_def")
                base_kwargs = dict(kwargs)
                base_kwargs.pop("xarray_obj", None)
                base_kwargs.pop("area_def", None)
                if base_kwargs.get("output_xarray") is None:
                    base_kwargs["output_xarray"] = xr.Dataset()
                result = None
                for dataset, group_vars in groups:
                    sub = xr.DataTree(name="multi_input")
                    source_ds = dataset.assign_attrs(plugin_kind="reader")
                    sub["source"] = xr.DataTree(source_ds, name="source")
                    if area_def is not None:
                        sector_ds = xr.Dataset(
                            attrs={
                                "plugin_kind": "sector",
                                "area_definition": area_def,
                            }
                        )
                        sub["sector"] = xr.DataTree(sector_ds, name="sector")
                    result = super()._invoke(
                        sub,
                        *args,
                        _obp_initiated=True,
                        **{**base_kwargs, "variables": group_vars},
                    )
                return result
        return super()._invoke(data, *args, _obp_initiated=_obp_initiated, **kwargs)

    def _pre_call(self, data=None, *args, _obp_initiated=False, **kwargs):
        """Prepare OBP interpolator inputs before invoking ``call``.

        Legacy interpolators expect ``area_def``, ``input_xarray``,
        ``output_xarray``, and ``varlist`` as call arguments. Under OBP, those
        values may arrive as DataTree dependencies and conduit-injected kwargs.
        Normalize them here so ``BaseClassPlugin._invoke`` can remain generic and
        still be the only method that calls ``call``.
        """
        # Workflow mode usually arrives here with a multi-input tree. Script
        # mode keeps the accumulated script tree in ``data``, then _invoke
        # extracts upstream reader/interpolator and sector nodes into conduit
        # kwargs such as ``xarray_obj`` and ``area_def``. Either shape needs
        # normalization to the legacy interpolator call signature.
        has_extracted_conduit_inputs = "xarray_obj" in kwargs or "area_def" in kwargs
        if _obp_initiated and (
            self._use_positional_unpacking(data, _obp_initiated)
            or has_extracted_conduit_inputs
        ):
            kwargs = self._prepare_obp_interpolator_kwargs(data, kwargs)
            data = super()._pre_call(
                data, *args, _obp_initiated=_obp_initiated, **kwargs
            )
            return data, kwargs

        return super()._pre_call(data, *args, _obp_initiated=_obp_initiated, **kwargs)

    def _prepare_obp_interpolator_kwargs(self, data, kwargs):
        """Populate legacy interpolator call kwargs from OBP inputs."""
        input_xarray = kwargs.pop("xarray_obj", None)
        variables = kwargs.pop("variables", None)
        area_def_found = kwargs.get("area_def") is not None

        if input_xarray is None or not area_def_found:
            input_xarray, area_def_found = self._collect_interpolator_inputs(
                data, input_xarray, area_def_found
            )

        if input_xarray is None:
            raise RuntimeError(
                "Error: Could not find an input dataset to interpolate for "
                f"interpolator plugin '{self.name}'."
            )

        if not area_def_found:
            attrs = getattr(input_xarray, "attrs", {})
            attrs_area_def = attrs.get("area_definition") or attrs.get("area_def")
            if attrs_area_def is not None:
                kwargs["area_def"] = attrs_area_def
                area_def_found = True

        if not area_def_found:
            raise RuntimeError(
                "Error: Could not determine an area definition for interpolator "
                f"plugin '{self.name}'. Provide an area_def directly, or include "
                "a sector step or sector input that can supply an area definition."
            )

        if kwargs.get("area_def") is None:
            raise RuntimeError(
                "Error: Could not determine an appropriate area definition to "
                "interpolate to. Please ensure your interpolator step depends on a "
                "sector before continuing."
            )

        kwargs["input_xarray"] = input_xarray
        kwargs.setdefault("output_xarray", xr.Dataset())
        if kwargs.get("varlist") is None:
            if isinstance(variables, dict):
                variables = [v for vs in variables.values() for v in vs]
            lat_dims = getattr(input_xarray.get("latitude"), "dims", None)
            varlist = []
            if isinstance(variables, list):
                # Target lat/lon come from area_def; interpolating them overwrites it.
                varlist = [
                    name
                    for name in variables
                    if name not in ("latitude", "longitude")
                    and name in input_xarray.variables
                ]
            if not varlist:
                product_name = kwargs.get("product_name")
                if product_name and product_name in input_xarray.variables:
                    varlist = [product_name]
            if not varlist:
                varlist = [
                    name
                    for name in input_xarray.variables
                    if name not in ("latitude", "longitude")
                    and (lat_dims is None or input_xarray[name].dims == lat_dims)
                ]
            kwargs["varlist"] = varlist

        return kwargs

    @staticmethod
    def _collect_interpolator_inputs(data, input_xarray=None, area_def_found=False):
        """Find interpolation input data and sector-derived area definitions."""
        if not isinstance(data, xr.DataTree):
            return input_xarray, area_def_found

        for group in data.groups:
            ds = data[group]
            if not hasattr(ds, "attrs") or not ds.attrs:
                continue
            if ds.attrs.get("plugin_kind") == "sector":
                area_def_found = True
            elif input_xarray is None:
                input_xarray = ds.to_dataset()

        return input_xarray, area_def_found


class InterpolatorsInterface(BaseClassInterface):
    """Interpolation routine to apply when reprojecting data."""

    name = "interpolators"
    plugin_class = BaseInterpolatorPlugin

    required_args = {
        "2d": ["area_def", "input_xarray", "output_xarray", "varlist"],
        "grid": ["area_def", "input_xarray", "output_xarray", "varlist"],
    }

    required_kwargs = {"2d": ["array_num"], "grid": ["array_num"]}


interpolators = InterpolatorsInterface()
