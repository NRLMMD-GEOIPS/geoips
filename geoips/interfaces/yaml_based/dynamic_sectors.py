# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Dynamic sectors interface module."""

import xarray as xr

from geoips.filenames.base_paths import PATHS as gpaths
from geoips.interfaces.base import BaseYamlPlugin, BaseYamlInterface
from geoips.pydantic_models.v1.sectors import DynamicSectorPluginModel
from geoips.utils.types.datatree_ditto import DataTreeDitto


class DynamicSectorPluginBase(BaseYamlPlugin):
    """The base class for all dynamic sector plugins.

    This class provides the functionality specific to dynamic sector plugin classes. It
    should not be instantiated directly. To access sector plugins, use
    `geoips.interfaces.dynamic_sectors`.
    """

    data_tree = True

    def call(
        self,
        data,
        sector_metadata_generator,
        trackfiles,
        closest_available=False,
        **kwargs
    ):
        r"""Return a DataTree with the sector's area-definition metadata.

        Parameters
        ----------
        data : xr.DataTree
            Upstream DataTree. Needed for dynamic sectors to determine the correct
            area definition based on the trackfile and start / end datetime of the
            input dataset.
        sector_metadata_generator : str
            The name of the Sector Metadata Generator plugin to use for parsing
            trackfile used for the dynamic sector.
        trackfiles : list[Path] | list[str]
            A list of pathlib.Path objects or strings representing on disk locations
            in which trackfiles for dynamic sectors can be found.
        closest_available : bool, default=False
            If True, grab the area definition that is associated with the lowest time
            difference between start and end datetime. If False, only grab the area
            definitions that are active during start to end datetime. Only applies if
            both start and end datetime are set.
        \\*\\*kwargs
            Step arguments (unused).

        Returns
        -------
        xr.DataTree
            A ``DataTreeDitto`` whose ``ds.attrs`` carry ``area_id``,
            ``area_extent``, ``shape``, and ``projection`` for downstream
            consumers (e.g. interpolator, filename formatter). Per the
            DataTree spec, this metadata lives in the step node's ``attrs``
            (there is no separate ``/metadata`` node).
        """
        self.smg = sector_metadata_generator
        self.trackfiles = trackfiles
        self.closest_available = closest_available
        # data.reader takes in the xarray.dataset object from the reader plugin. We'll
        # need to decide how to get this information dynamically and determine whether
        # or not we always want the dataset object corresponding to the reader, or just
        # the previous step's data contents.
        self.area_definition = self.get_area_definition(data.reader)
        ad = self.area_definition

        region = self.get("metadata", {}).get("region", {})
        if region:
            ad.sector_info = dict(region)

        ds = xr.Dataset(
            attrs={
                "area_id": getattr(ad, "area_id", self.name),
                "area_extent": getattr(ad, "area_extent", None),
                "shape": getattr(ad, "shape", None),
                "width": getattr(ad, "width", None),
                "height": getattr(ad, "height", None),
                "proj_dict": str(getattr(ad, "proj_dict", {})),
                "area_definition": ad,
                "plugin_kind": "dynamic_sector",
                "output_key": "area_def",
            }
        )
        return DataTreeDitto(ds, name=self.name)

    def __call__(
        self,
        data,
        sector_metadata_generator,
        trackfiles,
        closest_available=False,
        **kwargs
    ):
        """See ``call``."""
        return self.call(
            data=data,
            sector_metadata_generator=sector_metadata_generator,
            trackfiles=trackfiles,
            closest_available=closest_available,
            **kwargs
        )

    def get_area_definition(self, data):
        """Return the pyresample AreaDefinition for the sector."""
        if not hasattr(self, "_area_definition"):
            from geoips.sector_utils.utils import get_trackfile_area_defs

            self._area_definition = get_trackfile_area_defs(
                trackfiles=self.trackfiles,
                trackfile_parser=self.smg,
                tc_spec_template=self.name,
                start_datetime=data.start_datetime,
                end_datetime=data.end_datetime,
                closest_available=self.closest_available,
            )[0]
        return self._area_definition


class DynamicSectorsInterface(BaseYamlInterface):
    """Interface for dynamic sector plugins."""

    name = "dynamic_sectors"
    plugin_class = DynamicSectorPluginBase
    use_pydantic = gpaths["GEOIPS_USE_PYDANTIC"]
    # if sectors.get_plugin(<name>) is found to be a dynamic sector. Otherwise, a static
    # sector plugin model (I.e. SectorPluginModel) will be used for all other sector
    # types.


dynamic_sectors = DynamicSectorsInterface()
