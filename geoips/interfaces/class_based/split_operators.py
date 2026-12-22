# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Split operators interface class."""

from geoips.interfaces.class_based_plugin import BaseClassPlugin
from geoips.interfaces.base import BaseClassInterface


class BaseSplitOperatorPlugin(BaseClassPlugin, abstract=True):
    """Base class for GeoIPS split_operator plugins.

    A split operator expands a workflow. It turns one split step into one embedded
    workflow per branch, and decides what is different in each of them.

    Its `call` method receives the upstream DataTree and the arguments of the split
    step, and returns one DataTree with one named child per branch. Each branch carries
    the changes to make to the steps inside of the split (arguments or whole steps to
    add or replace) and, optionally, its own data.

    A split operator does not run the steps inside of the split, and it does not have
    access to the rest of the workflow. The order-based procflow is responsible for
    applying the changes, validating the expanded workflow, and running each branch.
    """

    data_tree = True

    @staticmethod
    def _use_positional_unpacking(data, _obp_initiated):
        """Return False so that `call` always receives the whole upstream DataTree.

        By default, a step that depends on two or more steps has its DataTree unpacked
        into separate arguments for legacy plugins. Split operators need the DataTree
        itself, no matter how many steps they depend on.

        This can be removed once DataTree-native plugins skip the legacy argument
        handling. See https://github.com/NRLMMD-GEOIPS/geoips/issues/1499.
        """
        return False


class SplitOperatorsInterface(BaseClassInterface):
    """Interface for expanding a workflow into multiple branches.

    For example, a workflow could be split by sector or by channel. The same steps are
    run for each branch, with any changes that the split operator makes to them.
    """

    name = "split_operators"
    plugin_class = BaseSplitOperatorPlugin

    required_args = {"standard": []}
    required_kwargs = {"standard": []}


split_operators = SplitOperatorsInterface()
