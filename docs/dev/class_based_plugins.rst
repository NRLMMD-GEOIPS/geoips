..
    !#######################################################################
    THIS SOURCE CODE IS PROPERTY OF THE GOVERNMENT OF THE UNITED STATES OF
    AMERICA. BY USING, MODIFYING, OR DISSEMINATING THIS SOURCE CODE, YOU ACCEPT
    THE TERMS AND CONDITIONS IN THE NRL OPEN LICENSE AGREEMENT. USE, MODIFICATION,
    AND DISSEMINATION ARE PERMITTED ONLY IN ACCORDANCE WITH THE TERMS AND
    CONDITIONS OF THE NRL OPEN LICENSE AGREEMENT. NO OTHER RIGHTS OR LICENSES
    ARE GRANTED. UNAUTHORIZED USE, SALE, CONVEYANCE, DISPOSITION, OR MODIFICATION
    OF THIS SOURCE CODE MAY RESULT IN CIVIL PENALTIES AND/OR CRIMINAL PENALTIES
    UNDER 18 U.S.C. § 641.
    !########################################################################

.. _class-based-plugins:

Class-Based Plugins in GeoIPS
=============================

In order to better support the :ref:`Order-Based Procflow (OBP) <order-based-procflow>`
currently in development, we are reshaping the way ``module-based plugins`` will work.

Instead of generating a plugin object via a class factory for a given module, we will
transform all module-based plugins to be true python classes. This accomplishes a few
things.

1. Transparency to the user/developer
2. Removes any 'black magic' related to how module-based plugins are transformed into a
   plugin object.
3. Clarifies the chain of inheritance and shared functionality among plugin objects.

Plugin Registry Impacts
-----------------------

In order to properly load any GeoIPS plugin, we make use of a plugin registry file. This
file contains metadata about every plugin which informs GeoIPS where all plugins are
located and what interface a given plugin falls under.

Previously, there were three top-level types for plugins. ``module-based, text-based,
and yaml-based``. In order to clarify the true type of module-based plugins, we've
changed their top-level type to ``class-based`` instead of ``module-based``. Even if a
plugin is truly ``module-based``, we store these plugins under the ``class-based`` key
since they are converted to a class-based plugin object at run time.

We've added an additional metadata field to capture this corner case. This new field is
titled ``is_derived_from_module`` and depicts whether or not a plugin was derived from a
module or is truly a class-based plugin. For all legacy module-based plugins, this field
will be set to true. This is later used via the plugin registry to determine which mode
it should use to load the requested plugin.

Converting a Module-Based Plugin to Class-Based
-----------------------------------------------

The conversion process for transforming a module-based plugin to a class-based plugin (CBP)
is very simple. It's essentially wrapping all plugin functionality with a class and adding
``self`` to all relevant function calls. The last steps needed to convert are to import
the relevant ``Base<interface>Plugin`` class, inherit from it, and to add a module-level
variable that points to the correct plugin class defined in that module. This is needed
for the plugin registry to be able to determine which object is truly the class-based
plugin to collect metadata from. This variable is titled ``PLUGIN_CLASS`` and should
point to the uninstantiated version of your class-based plugin.

Below we'll demonstrate the differences between a module-based plugin and a class-based
plugin.

Module-Based ``single_channel`` Algorithm Plugin
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: python

   # # # This source code is subject to the license referenced at
   # # # https://github.com/NRLMMD-GEOIPS.

   """Data manipulation steps for standard "single_channel" algorithm.

   Generalized algorithm to apply data manipulation steps in a standard order
   to apply corrections to a single channel output product.
   """

   import logging

   LOG = logging.getLogger(__name__)

   KtoC_conversion = -273.15

   interface = "algorithms"
   family = "list_numpy_to_numpy"
   name = "single_channel"


   def call(
      arrays,
      output_data_range=None,
      input_units=None,
      output_units=None,
      min_outbounds="crop",
      max_outbounds="crop",
      norm=False,
      inverse=False,
      sun_zen_correction=False,
      mask_night=False,
      max_day_zen=None,
      mask_day=False,
      min_night_zen=None,
      gamma_list=None,
      scale_factor=None,
      satellite_zenith_angle_cutoff=None,
   ):
      """Apply data range and requested corrections to a single channel product.

      Data manipulation steps for applying a data range and requested corrections
      to a single channel product

      Parameters
      ----------
      arrays : list of numpy.ndarray
         * list of numpy.ndarray or numpy.MaskedArray of channel data
         * MUST be length one for single_channel algorithm.
         * If applying solar zenith corrections and diurnal masking, the second index in
            the arrays list must be the solar zenith angle array. This is controlled in
            product YAML.
         * If applying a satellite zenith angle cutoff, the final index in the arrays
            list must be the satellite zenith angle array. This is controlled in the
            product YAML.
      output_data_range : list of float, default=None
         * list of min and max value for output data product.
         * This is applied LAST after all other corrections/adjustments
         * If None, use data min and max.
      input_units : str, default=None
         * Units of input data, for applying necessary conversions
         * If None, no conversion
      output_units : str, default=None
         * Units of output data, for applying necessary conversions
         * If None, no conversion
      min_outbounds : str, default='crop'
         * Method to use when applying bounds.  Valid values are:

               * retain: keep all pixels as is
               * mask: mask all pixels that are out of range
               * crop: set all out of range values to either min_val or max_val
               as appropriate
      max_outbounds : str, default='crop'
         * Method to use when applying bounds.  Valid values are:

               * retain: keep all pixels as is
               * mask: mask all pixels that are out of range
               * crop: set all out of range values to either min_val or max_val
               as appropriate
      norm : bool, default=False
         * Boolean flag indicating whether to normalize (True) or not (False)

               * If True, returned data will be in the range from 0 to 1
               * If False, returned data will be in the range from min_val to max_val
      inverse : bool, default=False
         * Boolean flag indicating whether to inverse (True) or not (False)

               * If True, returned data will be inverted
               * If False, returned data will not be inverted
      sun_zenith_correction : bool, default=False
         * Boolean flag indicating whether to apply solar zenith correction
            (True) or not (False)

               * If True, returned data will have solar zenith correction applied
               (see data_manipulations.corrections.apply_solar_zenith_correction)
               * If False, returned data will not be modified based on solar zenith
               angle
      satellite_zenith_angle_cutoff : float, default=None
         * Cutoff for masking data where satellite zenith angle exceeds threshold
         * If None, no masking

      Notes
      -----
      Order of operations, based on the passed arguments, is:

      1. Mask night
      2. Mask day
      3. Apply satellite zenith angle cutoff
      4. Apply solar zenith correction
      5. Apply gamma values
      6. Apply scale factor
      7. Convert units
      8. Apply data range.

      NOTE: If "norm=True" is specified, the "output_data_range" will NOT
      match the actual range of the returned data, since the normalized data
      will be returned between 0 and 1.

      If you require a different order of operations than that specified within
      "single_channel" algorithm, please create a new algorithm for your desired
      order of operations.

      Returns
      -------
      numpy.ndarray
         numpy.ndarray or numpy.MaskedArray of appropriately scaled channel data,
         in units "output_units".
      """
      data = arrays[0]
      if output_data_range is None:
         output_data_range = [data.min(), data.max()]

      # Mask everything greater than max_day_zen
      # day zenith angles are less than 90
      # night zenith angles are greater than 90
      if max_day_zen and len(arrays) >= 2:
         from geoips.data_manipulations.info import percent_unmasked
         from geoips.data_manipulations.corrections import mask_night

         sun_zenith = arrays[1]
         LOG.info("Percent unmasked day/night %s", percent_unmasked(data))
         data = mask_night(data, sun_zenith, max_day_zen)
         LOG.info("Percent unmasked day only %s", percent_unmasked(data))

      # Mask everything less than min_night_zen
      # day zenith angles are less than 90
      # night zenith angles are greater than 90
      if mask_day and min_night_zen and len(arrays) >= 2:
         from geoips.data_manipulations.info import percent_unmasked
         from geoips.data_manipulations.corrections import mask_day

         sun_zenith = arrays[1]
         LOG.info("Percent unmasked day/night %s", percent_unmasked(data))
         data = mask_day(data, sun_zenith, min_night_zen)
         LOG.info("Percent unmasked night only %s", percent_unmasked(data))

      if satellite_zenith_angle_cutoff is not None and len(arrays) >= 2:
         from geoips.data_manipulations.info import percent_unmasked
         from geoips.data_manipulations.corrections import apply_satellite_zenith_cutoff

         sat_zenith = arrays[-1]
         data = apply_satellite_zenith_cutoff(
               data, sat_zenith, satellite_zenith_angle_cutoff
         )
         LOG.info(
               "Percent unmasked after zenith angle cutoff %s", percent_unmasked(data)
         )

      if sun_zen_correction and len(arrays) >= 2:
         sun_zenith = arrays[1]
         from geoips.data_manipulations.corrections import apply_solar_zenith_correction

         data = apply_solar_zenith_correction(data, sun_zenith)

      if gamma_list is not None:
         from geoips.data_manipulations.corrections import apply_gamma

         for gamma in gamma_list:
               data = apply_gamma(data, gamma)

      if scale_factor is not None:
         from geoips.data_manipulations.corrections import apply_scale_factor

         data = apply_scale_factor(data, scale_factor)

      from geoips.data_manipulations.conversions import unit_conversion

      data = unit_conversion(data, input_units, output_units)

      from geoips.data_manipulations.corrections import apply_data_range

      data = apply_data_range(
         data,
         min_val=output_data_range[0],
         max_val=output_data_range[1],
         min_outbounds=min_outbounds,
         max_outbounds=max_outbounds,
         norm=norm,
         inverse=inverse,
      )

      return data

Class-Based ``single_channel`` Algorithm Plugin
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: python

   # # # This source code is subject to the license referenced at
   # # # https://github.com/NRLMMD-GEOIPS.

   """Data manipulation steps for standard "single_channel" algorithm.

   Generalized algorithm to apply data manipulation steps in a standard order
   to apply corrections to a single channel output product.
   """

   import logging

   from geoips.base_class_plugins import BaseAlgorithmPlugin

   LOG = logging.getLogger(__name__)


   class SingleChannelAlgorithmPlugin(BaseAlgorithmPlugin):
      """Plugin class for the single channel algorithm.

      Applies a series of masking and data manipulation to a series of arrays containing
      data from a single channel.
      """

      KtoC_conversion = -273.15

      interface = "algorithms"
      family = "list_numpy_to_numpy"
      name = "single_channel_cb"

      def call(
         self,
         arrays,
         output_data_range=None,
         input_units=None,
         output_units=None,
         min_outbounds="crop",
         max_outbounds="crop",
         norm=False,
         inverse=False,
         sun_zen_correction=False,
         mask_night=False,
         max_day_zen=None,
         mask_day=False,
         min_night_zen=None,
         gamma_list=None,
         scale_factor=None,
         satellite_zenith_angle_cutoff=None,
      ):
         """Apply data range and requested corrections to a single channel product.

         Data manipulation steps for applying a data range and requested corrections
         to a single channel product.

         Parameters
         ----------
         arrays : list of numpy.ndarray
               * list of numpy.ndarray or numpy.MaskedArray of channel data
               * MUST be length one for single_channel algorithm.
               * If applying solar zenith corrections and diurnal masking, the second index
               in the arrays list must be the solar zenith angle array. This is
               controlled in product YAML.
               * If applying a satellite zenith angle cutoff, the final index in the arrays
               list must be the satellite zenith angle array. This is controlled in the
               product YAML.
         output_data_range : list of float, default=None
               * list of min and max value for output data product.
               * This is applied LAST after all other corrections/adjustments
               * If None, use data min and max.
         input_units : str, default=None
               * Units of input data, for applying necessary conversions
               * If None, no conversion
         output_units : str, default=None
               * Units of output data, for applying necessary conversions
               * If None, no conversion
         min_outbounds : str, default='crop'
               * Method to use when applying bounds.  Valid values are:

                  * retain: keep all pixels as is
                  * mask: mask all pixels that are out of range
                  * crop: set all out of range values to either min_val or max_val
                     as appropriate
         max_outbounds : str, default='crop'
               * Method to use when applying bounds.  Valid values are:

                  * retain: keep all pixels as is
                  * mask: mask all pixels that are out of range
                  * crop: set all out of range values to either min_val or max_val
                     as appropriate
         norm : bool, default=False
               * Boolean flag indicating whether to normalize (True) or not (False)

                  * If True, returned data will be in the range from 0 to 1
                  * If False, returned data will be in the range from min_val to max_val
         inverse : bool, default=False
               * Boolean flag indicating whether to inverse (True) or not (False)

                  * If True, returned data will be inverted
                  * If False, returned data will not be inverted
         sun_zenith_correction : bool, default=False
               * Boolean flag indicating whether to apply solar zenith correction
               (True) or not (False)

                  * If True, returned data will have solar zenith correction applied
                     (see data_manipulations.corrections.apply_solar_zenith_correction)
                  * If False, returned data will not be modified based on solar zenith
                     angle
         satellite_zenith_angle_cutoff : float, default=None
               * Cutoff for masking data where satellite zenith angle exceeds threshold
               * If None, no masking

         Notes
         -----
         Order of operations, based on the passed arguments, is:

         1. Mask night
         2. Mask day
         3. Apply satellite zenith angle cutoff
         4. Apply solar zenith correction
         5. Apply gamma values
         6. Apply scale factor
         7. Convert units
         8. Apply data range.

         NOTE: If "norm=True" is specified, the "output_data_range" will NOT
         match the actual range of the returned data, since the normalized data
         will be returned between 0 and 1.

         If you require a different order of operations than that specified within
         "single_channel" algorithm, please create a new algorithm for your desired
         order of operations.

         Returns
         -------
         numpy.ndarray
               numpy.ndarray or numpy.MaskedArray of appropriately scaled channel data,
               in units "output_units".
         """
         data = arrays[0]
         if output_data_range is None:
               output_data_range = [data.min(), data.max()]

         # Mask everything greater than max_day_zen
         # day zenith angles are less than 90
         # night zenith angles are greater than 90
         if max_day_zen and len(arrays) >= 2:
               from geoips.data_manipulations.info import percent_unmasked
               from geoips.data_manipulations.corrections import mask_night

               sun_zenith = arrays[1]
               LOG.info("Percent unmasked day/night %s", percent_unmasked(data))
               data = mask_night(data, sun_zenith, max_day_zen)
               LOG.info("Percent unmasked day only %s", percent_unmasked(data))

         # Mask everything less than min_night_zen
         # day zenith angles are less than 90
         # night zenith angles are greater than 90
         if mask_day and min_night_zen and len(arrays) >= 2:
               from geoips.data_manipulations.info import percent_unmasked
               from geoips.data_manipulations.corrections import mask_day

               sun_zenith = arrays[1]
               LOG.info("Percent unmasked day/night %s", percent_unmasked(data))
               data = mask_day(data, sun_zenith, min_night_zen)
               LOG.info("Percent unmasked night only %s", percent_unmasked(data))

         if satellite_zenith_angle_cutoff is not None and len(arrays) >= 2:
               from geoips.data_manipulations.info import percent_unmasked
               from geoips.data_manipulations.corrections import (
                  apply_satellite_zenith_cutoff,
               )

               sat_zenith = arrays[-1]
               data = apply_satellite_zenith_cutoff(
                  data, sat_zenith, satellite_zenith_angle_cutoff
               )
               LOG.info(
                  "Percent unmasked after zenith angle cutoff %s", percent_unmasked(data)
               )

         if sun_zen_correction and len(arrays) >= 2:
               sun_zenith = arrays[1]
               from geoips.data_manipulations.corrections import (
                  apply_solar_zenith_correction,
               )

               data = apply_solar_zenith_correction(data, sun_zenith)

         if gamma_list is not None:
               from geoips.data_manipulations.corrections import apply_gamma

               for gamma in gamma_list:
                  data = apply_gamma(data, gamma)

         if scale_factor is not None:
               from geoips.data_manipulations.corrections import apply_scale_factor

               data = apply_scale_factor(data, scale_factor)

         from geoips.data_manipulations.conversions import unit_conversion

         data = unit_conversion(data, input_units, output_units)

         from geoips.data_manipulations.corrections import apply_data_range

         data = apply_data_range(
               data,
               min_val=output_data_range[0],
               max_val=output_data_range[1],
               min_outbounds=min_outbounds,
               max_outbounds=max_outbounds,
               norm=norm,
               inverse=inverse,
         )

         return data


   PLUGIN_CLASS = SingleChannelAlgorithmPlugin

Diving Deeper
-------------

.. note::

   This section is mainly intended for developers or those who care about the
   intricacies of class-based work under the hood.

There are a few major benefits to converting module-based plugins to class-based plugins.
We've already outlined some in a previous section (such as shared functionality by moving
common methods to a parent class), but there are more complex advantages as well that
wouldn't necessarily be seen by someone just making use of GeoIPS' software.

As we've detailed, every CBP must have a ``call`` function. If we inspect the top-most
parent class that every CBP inherits from, we wrap the ``call`` function to call an
``_invoke`` method instead which is responsible for many tasks. As you may recall, every
CBP has a family. Take for example an algorithm plugin of the family
``list_numpy_to_numpy``. This means that the algorithm expects a list of numpy arrays
to operate on. Since the Order-Based Procflow (OBP) operates only on xarray.Datatree
objects, this causes a problem. Therefore, it's the responsibility of ``_invoke`` to
perform data type conversions before triggering the algorithm's ``call`` method.

In simple terms, ``_invoke`` operates in
essentially 4 steps.

::

   _invoke(data=None, *args, **kwargs)

   +----------------------------------+
   |   Filter out unaccepted kwargs   |
   +-----------------+----------------+
                     |
                     v
   +----------------------------------+
   |  Convert data to expected type   |  # _pre_call
   +-----------------+----------------+
                     |
                     v
   +----------------------------------+
   |            CBP.call()            |
   +-----------------+----------------+
                     |
                     v
   +----------------------------------+
   |  Convert output back to Datatree |  # _post_call
   +-----------------+----------------+

The flowchart above depicts what happens to data by default when a CBP is called. If
desired, you can override this functionality by creating your own ``_pre_call`` and/or
``_post_call`` methods on your CBP. Keep in mind that ``_post_call`` should output a
xarray.Datatree object, otherwise the OBP will fail.