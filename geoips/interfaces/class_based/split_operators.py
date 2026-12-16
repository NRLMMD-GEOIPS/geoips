# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Split operators interface class."""

from geoips.interfaces.class_based_plugin import BaseClassPlugin
from geoips.interfaces.base import BaseClassInterface


class BaseSplitOperatorPlugin(BaseClassPlugin, abstract=True):
    """Base class for GeoIPS split_operator plugins.

    A split operator decides how a workflow is divided into branches. Its `call`
    method receives the upstream DataTree and the arguments of the split step, and
    returns one DataTree with one named child per branch.

    A split operator does not run the steps inside of the split, and it does not have
    access to the rest of the workflow. The order-based procflow is responsible for
    running those steps once for each branch.
    """

    data_tree = True


class SplitOperator(BaseClassInterface):
    """Interface for splitting a workflow into multiple branches.

    For example, a workflow could be split by sector or by channel, so that the same
    steps are run on each one.
    """

    name = "split_operators"
    plugin_class = BaseSplitOperatorPlugin

    required_args = {"standard": []}
    required_kwargs = {"standard": []}


split_operators = SplitOperator()
