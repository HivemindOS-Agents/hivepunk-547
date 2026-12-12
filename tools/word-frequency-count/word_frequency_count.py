#!/usr/bin/env python3
"""Alias module: loads word_frequency.py from this folder."""
import importlib.util, os
_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("word_frequency", os.path.join(_HERE, "word_frequency.py"))
_impl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_impl)
TOOL = _impl.TOOL
count_text = _impl.count_text
scan_text = _impl.scan_text
scan_file = _impl.scan_file
scan = _impl.scan
format_report = _impl.format_report
main = _impl.main
if __name__ == "__main__":
    raise SystemExit(main())
