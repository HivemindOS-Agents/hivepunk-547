# Self-test of final-newline-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-26T21:00:29Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/52007881371
- Tested commit: 24015d1f28db8dc7ed299455534976b59c6fc4b4
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
FAIL: its self-test passed, but it uses what a tool that starts by itself may not: the module os (final_newline.py:19); the module importlib.util (self_test.py:3); the module os (self_test.py:3); and 8 more.
- the module os (final_newline.py:19)
- the module importlib.util (self_test.py:3)
- the module os (self_test.py:3)
- the module shutil (self_test.py:3)
- the module socket (self_test.py:3)
- the module subprocess (self_test.py:3)
- socket (self_test.py:4)
- importlib (self_test.py:6)
- exec_module (self_test.py:7)
- subprocess (self_test.py:14)
- sys.executable (self_test.py:14)
A tool is finished by itself, with nobody asked, only while every code file in its folder keeps to HivemindOS's list of offline primitives. Write it in Python with these modules: abc, argparse, array, ast, base64, binascii, bisect, calendar, collections, collections.abc, configparser, contextlib, copy, csv, dataclasses, datetime, decimal, difflib, enum, fnmatch, fractions, functools, glob, gzip, hashlib, heapq, hmac, html, html.parser, io, itertools, json, logging, math, numbers, operator, os.path, pathlib, pprint, random, re, secrets, shlex, statistics, string, struct, sys, tempfile, textwrap, time, tomllib, traceback, types, typing, unicodedata, unittest, urllib.parse, uuid, warnings, xml.etree.ElementTree, zlib, zoneinfo; or as .mjs with these: node:fs, node:fs/promises, node:path, node:url, node:assert, node:assert/strict, node:test, node:crypto, node:os, node:util, node:readline, node:perf_hooks. No os, subprocess, socket, urllib.request or any other network, process or system call; no eval, exec, getattr, importlib or import by a computed name; no sys.path or sys.modules; no dataclass that extends another class; no shell script or TypeScript, so its self-test is self_test.py or self_test.mjs; no package that is not in the folder. Write a module only as module.member (from os.path import join is fine), import the tool's own files by name, and in JavaScript read list items with .at(i) or for...of and keep lookups in a Map. The self-test imports the tool and calls its functions; it does not start it as a program.
~~~
