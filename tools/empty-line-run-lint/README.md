# empty-line-run-lint

opportunity: none

Scans text files for runs of 3 or more consecutive blank lines.
A blank line is a line that is empty or contains only whitespace.

## Usage

~~~sh
python3 empty_line_run.py fixtures/sample.txt
python3 empty_line_run.py --format json fixtures/sample.txt other.txt
~~~

Text output reports one finding per run:

~~~text
PATH:LINE: empty_line_run length=N
~~~

It then prints `OK N` where N is the number of clean files scanned
(files with no findings), when N is greater than zero.

JSON output is an object with `files` (each path and its findings),
`ok` (clean file count), and `total_findings`.

Exit code is 1 when any finding is reported, otherwise 0.

## Sample

`fixtures/sample.txt` contains a run of 3 blank lines starting at line 3.

## Untested

This tool was not run by the builder. The owner should run
`python3 self_test.py` in this folder. Untested code is marked untested.
Behaviour on binary files, very large files, and files with unusual
encodings has not been checked.
