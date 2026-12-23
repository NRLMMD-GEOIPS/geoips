# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

# This script calls pytest with standard arguments, and redirects output to
# $GEOIPS_OUTDIRS/logs/pytests.  Called as:
#     interactive_pytest.sh [interactive-pytest-command] [repopath] [explicit-pytest-args]

usage_message="""

interactive_pytest.sh will intelligently redirect output from
individual integration tests to individual log files.

Usage:

interactive_pytest.sh all repopath [explicit-pytest-args]

    * pre-defined-command  - REQUIRED 'all' is only supported argument now, must pass pytest arguments in as needed.
    * repopath             - REQUIRED path to repository you would like to run pytest on
    * explicit-pytest-args - OPTIONAL explicit additional arguments to pass to pytest

    Call with the pre-defined 'all' command:

    all              - Only supported argument now 'all'. Run EVERYTHING marked 'integration', with any specified arguments passed in.

Only includes marker 'integration' so must explicitly include non-integration tests from
integration test scripts to run everything! (E.g. geoips repo includes a call to
pytest -q --tb=short --capture=sys -m 'not integration and not disabled and not system'
which ensures all non-integration tests are called as a group when calling
interactive_pytest.)

Example usage:

interactive_pytest.sh all           \$GEOIPS_PACKAGES_DIR -m 'not optional and not disabled'
interactive_pytest.sh all           \$GEOIPS_PACKAGES_DIR -m 'not disabled'
interactive_pytest.sh all           \$GEOIPS_PACKAGES_DIR -m 'realtime'
interactive_pytest.sh all           \$GEOIPS_PACKAGES_DIR -m 'system'
interactive_pytest.sh all           \$GEOIPS_PACKAGES_DIR -m 'not system'
interactive_pytest.sh all           \$GEOIPS_PACKAGES_DIR/geoips -k amsr2.global
"""

repopath=`dirname $0`/../../
repopath=`realpath $repopath`
interactive_pytest_request="$1"
# Remove first argument
shift
repopath="$1"
# Remove second argument
shift
# Grab the rest of the arguments to pass through unchanged
# Just use $@ directly
# additional_args="$@"

if [[ "$repopath" == "" ]]; then
    echo "ERROR: Must pass at least 2 arguments."
    echo "$usage_message"
    exit 1
fi

# Make sure second argument is actually a directory if it exists.
if [[ ! -d "$repopath" ]]; then
    echo "ERROR: Second argument must be valid directory."
    echo "$usage_message"
    exit 1
fi

# If the user did not specifically request suppression or no suppression of failed
# log outputs, then do not suppress the failed log outputs by default.
# This ensures all log outputs end up in a single file for easy querying.
# Set to true for a cleaner interactive log output.
if [[ "$GEOIPS_TEST_SUPPRESS_PYTEST_FAILED_LOG_CONTENTS" == "" ]]; then
    export GEOIPS_TEST_SUPPRESS_PYTEST_FAILED_LOG_CONTENTS="False"
fi

# Set full path to repo, and grab the .
if [[ "$repopath" != "" ]]; then
    repopath=`realpath $repopath`
fi

# Make sure we're calling on geoips repositories.
if [[ "$repopath" != "$GEOIPS_PACKAGES_DIR"* ]]; then
    echo "ERROR: Repo must live in GEOIPS_PACKAGES_DIR."
    echo "    $repopath"
    echo "$usage_message"
    exit 1
fi

# Make sure the interactive_pytest_request argument is expected.
if [[ "$interactive_pytest_request" != "all" ]]; then
    echo "ERROR: Single pre-defined-command 'all' supported"
    echo "$usage_message"
    exit 1
fi

# These should probably be markers, but for now just explicitly point to the test
# folders.
# I believe we do NOT want --capture=no and --tb=short for unit
# tests, but we DO want --capture=no and --tb=short for
# integration tests, since integration tests explicitly
# redirect all output to a file, but unit tests we
# only get the output pytest wants to give us.  If
# we continue to get spammed with large amounts of
# output on errors, we can readdress this for unit tests.

testpath=$repopath
s_arg="--capture=no --tb=short -m integration"

reponame=`basename $repopath`
logdir=$GEOIPS_OUTDIRS/logs/pytests/interactive_pytest
integration_test_logdir=$GEOIPS_OUTDIRS/logs/pytests/integration
mkdir -p $logdir
mkdir -p $integration_test_logdir
logfname=$logdir/`date -u +%Y%m%d.%H%M%S`_${reponame}_${interactive_pytest_request}.log

currdir=$PWD
starting_output="""
`date -u`
Calling:
currdir=$PWD
cd $testpath
pytest $s_arg "$@"
cd $currdir
Log output: $logfname

To see all recent logs (since log filenames don't print out until AFTER each command is complete):
ls -lthr $integration_test_logdir/*
"""

echo "$starting_output"
echo "$starting_output" >> $logfname 2>&1

start_time=`date +%s`

# --rootdir $testpath does not seem to do the same as cd $testpath. Way fewer tests.
# Previous comment regarding test_dirname (which is no longer used, but good to keep
# the idea of NOT passing empty strings to pytest in mind for any potential future
# updates to this script)
# Also note you must be very careful about passing empty strings to pytest, if any of
# the arguments that get passed in with "" are empty variables, then "" gets passed
# into pytest as an actual directory argument, resulting in pytest running on ALL
# files and directories at the top level regardless of what you pass in as test_dirname.
# So ensure if this script is updated, we never include empty variables in "".
currdir=$PWD; cd $testpath; pwd
if [[ "$@" == "" ]]; then
    /usr/bin/time -v pytest $s_arg 2>&1 | tee -ai $logfname
    retval=${PIPESTATUS[0]}
else
    /usr/bin/time -v pytest $s_arg "$@" 2>&1 | tee -ai $logfname
    retval=${PIPESTATUS[0]}
fi

cd $currdir
end_time=`date +%s`

total_time=$((end_time-start_time))

passed_log_files=""
failed_log_files=""

while IFS= read -r line ; do
    passed_log_files="$passed_log_files ${line/PASSED LOG FILE: /}"
done < <(grep "PASSED LOG FILE: " $logfname)

while IFS= read -r line ; do
    failed_log_files="$failed_log_files ${line/FAILED LOG FILE: /}"
done < <(grep "FAILED LOG FILE: " $logfname)



# Standard copy/pasteable output for reference
final_output="""
Testing Complete, summarized interactive_pytest output:

`grep -hE 'PRODUCTPATH' $passed_log_files $failed_log_files`

`grep "PASSED LOG FILE: " $logfname`
`grep "FAILED LOG FILE: " $logfname`

`grep "User time (seconds): " $logfname`
`grep "System time (seconds): " $logfname`
`grep "Elapsed (wall clock) time (h:mm:ss or m:ss): " $logfname`
`grep "Percent of CPU this job got: " $logfname`
`grep "Maximum resident set size (kbytes): " $logfname`

$reponame  $interactive_pytest_request
args       "$@"
return     $retval
total time $total_time
`date -u`
user       $USER
Log file   $logfname

Final return value: $retval
"""

echo "$final_output"
echo "$logfname"
echo "$final_output" >> $logfname 2>&1

GEOIPS_IS_FUN=${GEOIPS_IS_FUN:-False}
if [[ "$retval" == "0" ]]; then
    echo ""
    echo "Test successful!"
    if [[ "${GEOIPS_IS_FUN^^}" == "TRUE" ]]; then
    echo """
           .-''''''-.
         .'  __  __  '.
        /   (o)  (o)   \\
       |                |
       |   __________   |
        \  |__|__|__|  /
         '.          .'
           '-......-'
The GeoIPS is pleased with this test.
"""
    fi
else
    if [[ "${GEOIPS_IS_FUN^^}" == "TRUE" ]]; then
echo """
            .-''''''-.
          .'  \\    /  '.
         /   (o)  (o)   \\
        |    ________    |
        |   /|__|__||\\   |
         \\  \\        /  /
          '. '------' .'
            '-......-'
The GeoIPS is angry with this test.
"""
    fi
fi

# Must return appropriately!
exit $retval
