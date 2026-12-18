# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Subprocess/CMD helpers for GeoIPS."""

import logging
import os
import select
import subprocess

LOG = logging.getLogger(__name__)


def print_cmd_output(
    stdout,
    stderr,
    output_log_fname=None,
    stdout_newline_replace_val=None,
    use_logging=True,
    use_print=False,
    prefix=True,
):
    """Print the command output from subprocess."""
    if stdout:
        if stdout_newline_replace_val is not None:
            if use_print:
                print(stdout.replace("\n", "; "))
            if use_logging:
                LOG.info(stdout.replace("\n", "; "))
        else:
            if use_print:
                print(stdout)
            if use_logging:
                LOG.info(stdout)
        if output_log_fname is not None:
            with open(output_log_fname, "a") as fobj:
                if prefix:
                    fobj.write("\n\nSTDOUT:\n")
                fobj.writelines(stdout)
    if stderr:
        if use_print:
            print(stderr)
        if use_logging:
            LOG.info(stderr)
        if output_log_fname is not None:
            with open(output_log_fname, "a") as fobj:
                if prefix:
                    fobj.write("\nSTDERR:\n")
                fobj.writelines(stderr)
    return 0


def call_cmd(
    cmd,
    output_log_fname=None,
    stdout_newline_replace_val=None,
    use_logging=True,
    use_print=False,
    pipe=False,
    cwd=None,
):
    """Call command using subprocess.run, and log to specified log file if requested."""
    if output_log_fname and not os.path.exists(os.path.dirname(output_log_fname)):
        os.makedirs(os.path.dirname(output_log_fname), exist_ok=True)
    if use_logging:
        LOG.info("    Calling: '%s'", " ".join(cmd))
    if use_print:
        print("    Calling: '%s'", " ".join(cmd))
    if output_log_fname is not None:
        if use_logging:
            LOG.info(f"    Log filename: {output_log_fname}")
        if use_print:
            print(f"    Log filename: {output_log_fname}")
    if not pipe:
        ret = subprocess.run(cmd, capture_output=True)
        retval = ret.returncode
        stdout = log_friendly_subprocess_stdouterr(ret, "stdout")
        stderr = log_friendly_subprocess_stdouterr(ret, "stderr")
        print_cmd_output(
            stdout,
            stderr,
            output_log_fname=output_log_fname,
            stdout_newline_replace_val=stdout_newline_replace_val,
            use_logging=use_logging,
            use_print=use_print,
        )
    else:
        retval, stdout, stderr = call_cmd_pipe(
            cmd,
            output_log_fname=output_log_fname,
            stdout_newline_replace_val=stdout_newline_replace_val,
            use_logging=use_logging,
            use_print=use_print,
            cwd=cwd,
        )
    return retval, stdout, stderr


def call_cmd_pipe(
    cmd,
    output_log_fname=None,
    stdout_newline_replace_val=None,
    use_logging=True,
    use_print=False,
    cwd=None,
):
    """Call command using Popen, and log to specified log file if requested."""
    p = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd
    )
    stdout = []
    stderr = []

    # Make the file descriptors non-blocking
    os.set_blocking(p.stdout.fileno(), False)
    os.set_blocking(p.stderr.fileno(), False)

    while True:
        reads = [p.stdout.fileno(), p.stderr.fileno()]
        ret = select.select(reads, [], [], 0.1)

        read_stderr = None
        read_stdout = None
        for fd in ret[0]:
            if fd == p.stdout.fileno():
                read_stdout = p.stdout.read()
                # for the return
                stdout.append(read_stdout)
            if fd == p.stderr.fileno():
                read_stderr = p.stderr.read()
                # for the return
                stderr.append(read_stderr)
        print_cmd_output(
            read_stdout,
            read_stderr,
            output_log_fname=output_log_fname,
            stdout_newline_replace_val=stdout_newline_replace_val,
            use_logging=use_logging,
            use_print=use_print,
            prefix=False,
        )

        if p.poll() is not None:
            break

    remaining_stdout = p.stdout.read()
    remaining_stderr = p.stderr.read()
    # For the return
    stdout.append(remaining_stdout)
    stderr.append(remaining_stderr)

    # LOG.info("Printing remaining output")
    print_cmd_output(
        remaining_stdout,
        remaining_stderr,
        output_log_fname=output_log_fname,
        stdout_newline_replace_val=stdout_newline_replace_val,
        use_logging=use_logging,
        use_print=use_print,
        prefix=False,
    )

    p.stdout.close()
    p.stderr.close()
    returncode = p.wait()
    return returncode, stdout, stderr


def _remove_empty_lines(lines, std_type):
    """Remove empty lines from stdout and stderr."""
    clean_lines = [f"> {x}" for x in lines.split("\n") if x != ""]

    # If std_type was passed in, pre-pend the output with std_type
    if std_type:
        ret_str = f"{std_type}:\n" + "\n".join(clean_lines)
    # If there is no output, return empty string
    elif not clean_lines:
        ret_str = ""
    # Otherwise, just print the output itself
    else:
        ret_str = "\n".join(clean_lines)
    return ret_str


def log_friendly_subprocess_stdouterr(subprocess_output, std_type):
    """Make a log friendly string for either stdout or stderr.

    Parameters
    ----------
    subprocess_output : subprocess.run output
        Output of subprocess.run with check_output=True
    std_type : str
        Specify either stdout or stderr

    Returns
    -------
    str
        Log friendly string of stdout/stderr
    """
    if std_type == "stdout":
        std = subprocess_output.stdout
    else:
        std = subprocess_output.stderr
    decoded = std.decode("utf-8")
    return _remove_empty_lines(decoded, std_type)
