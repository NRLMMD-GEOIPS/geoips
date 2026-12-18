.. dropdown:: Distribution Statement

 | # # # This source code is subject to the license referenced at
 | # # # https://github.com/NRLMMD-GEOIPS.

.. _split_operators_functionality:

Split Operators in GeoIPS
***************************

A split operator is a class-based GeoIPS plugin that expands a workflow. It turns
one split step into one embedded workflow per branch, and decides what is different
in each branch. For example, a workflow can be split by sector, so that the same
steps run once for each sector in a list.

The steps inside the split are the same for every branch. The split operator only
says what changes in each one: an argument to set, or a step to add or replace.
The order-based procflow applies those changes, checks the expanded workflow, and
runs each branch.

For the built-in split operators, see the `split_operators directory
<https://github.com/NRLMMD-GEOIPS/geoips/tree/main/geoips/plugins/classes/split_operators>`_.

In an :ref:`Order-Based Processing workflow <order-based-processing>`, a
split operator is a ``split_operator`` step that typically depends on the reader
output.

Plugin arguments
================

The arguments accepted by a split operator step (validated in
:ref:`Order-Based Processing workflows <order-based-processing>`) are defined by the model
below. These fields are generated directly from the code, so they always reflect the
current validation rules.

.. autopydantic_model:: geoips.pydantic_models.v1.split_operators.SplitOperatorArgumentsModel
   :noindex:
