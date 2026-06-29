# fit-ipp-ippcode-interpreter

> Interprets the XML representation of IPPcode21; ships with a PHP test harness.

## Overview
The execution half of the IPP project (course **IPP**, project 2). `interpret.py` loads the **XML** produced by [the parser](https://github.com/xolinator/fit-ipp-ippcode-parser), builds the instruction list, and **interprets** it — managing frames, a data stack, jumps/labels, arithmetic and I/O. A **PHP** test framework (`test.php`) runs the whole toolchain against test cases and produces an HTML report.

## Files
- `interpret.py` — the interpreter
- `test.php` — automated test harness
- `readme2.pdf` — documentation

## Tech
Python 3.8 (ElementTree), PHP 7.4.

## Run
```sh
python3 interpret.py --source=program.xml --input=in.txt
```

---

*Coursework from FIT VUT / BUT Brno — Faculty of Information Technology. Author: Oliver Golec (`xgolec00`).*
