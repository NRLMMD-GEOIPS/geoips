# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit test for GeoIPS CLI `test sector` command.

See geoips/commandline/ancillary_info/cmd_instructions.yaml for more information.
"""

import pytest

from tests.unit_tests.commandline.cli_top_level_tester import BaseCliTest

# Stands in for the output directory in the parametrized args, and is replaced with a
# path under tmp_path when the test runs. Test IDs are built from the args, and
# pytest-xdist requires them to be identical on every worker, so they can't contain a
# real path that may differ between workers.
OUTDIR_PLACEHOLDER = "<outdir>"


class TestGeoipsTestSector(BaseCliTest):
    """Unit Testing Class for Test Sector Command."""

    @property
    def command_combinations(self):
        """A list of call signatures for the GeoipsTestSector command.

        This includes failing cases as well.
        """
        if not hasattr(self, "_cmd_list"):
            base_args = ["geoips", "test", "sector"]
            outdir_args = ["--outdir", OUTDIR_PLACEHOLDER]
            self._cmd_list = []
            # Only creating two sectors here as they'll hit the same code locations.
            # Just want to make sure we get 100% coverage and don't create a ton of new
            # files.
            # The only case that writes to the default output directory. The others
            # would overwrite the same files there, possibly from several workers.
            self._cmd_list.append(base_args + ["goes_east"])
            self._cmd_list.append(
                base_args + ["goes_east", "--gridlines"] + outdir_args
            )
            self._cmd_list.append(
                base_args + ["goes_east", "--gridlines", "--labels"] + outdir_args
            )
            self._cmd_list.append(
                base_args
                + ["goes_east", "--gridlines", "--labels", "top", "right"]
                + outdir_args
            )
            self._cmd_list.append(base_args + ["australia", "--overlay"] + outdir_args)
            self._cmd_list.append(
                base_args + ["australia", "--overlay", "--gridlines"] + outdir_args
            )
            self._cmd_list.append(
                base_args
                + ["australia", "--overlay", "--gridlines", "--labels"]
                + outdir_args
            )
            self._cmd_list.append(
                base_args
                + ["australia", "--overlay", "--gridlines", "--labels", "left"]
                + outdir_args
            )
            self._cmd_list.append(base_args + ["japan"] + outdir_args)
            # Add argument list to retrieve help message
            self._cmd_list.append(base_args + ["-h"])
            # Add argument list with non existent sector
            self._cmd_list.append(base_args + ["non_existent_sector"])
        return self._cmd_list

    def check_error(self, args, error):
        """Ensure that the 'geoips test sector ...' error output is correct.

        Parameters
        ----------
        args: 2D list of str
            - The arguments used to call the CLI (expected to fail)
        error: str
            - Multiline str representing the error output of the CLI call
        """
        assert "To use, type `geoips test sector <sector_name>" in error

    def check_output(self, args, output):
        """Ensure that the 'geoips test sector ...' successful output is correct.

        Parameters
        ----------
        args: 2D list of str
            - The arguments used to call the CLI
        output: str
            - Multiline str representing the output of the CLI call
        """
        # The args provided are valid, so test that the output is actually correct
        if "-h" in args:
            assert "To use, type `geoips test sector <sector_name>" in output
        else:
            assert f"{args[3]}.png" in output


test_sub_cmd = TestGeoipsTestSector()


@pytest.mark.parametrize(
    "args",
    test_sub_cmd.command_combinations,
    ids=test_sub_cmd.generate_id,
)
def test_command_combinations(monkeypatch, tmp_path, args):
    """Test all 'geoips test sector ...' commands.

    This test covers valid combinations of commands for the 'geoips test sector'
    command. We also test invalid commands, to ensure that the proper help documentation
    is provided for those using the command incorrectly.

    Parameters
    ----------
    args: 2D array of str
        - List of arguments to call the CLI with (ie. ['geoips', 'test', 'sector'])
    """
    # Use a directory that doesn't exist yet, so that the command has to create it.
    outdir = tmp_path / "sector_output"
    uses_outdir = OUTDIR_PLACEHOLDER in args
    args = [str(outdir) if arg == OUTDIR_PLACEHOLDER else arg for arg in args]
    test_sub_cmd.test_command_combinations(monkeypatch, args)
    if uses_outdir:
        assert (outdir / f"{args[3]}.png").is_file()
