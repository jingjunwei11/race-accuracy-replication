"""Diagnostic runs of the two individual strategies described in §1.1.
Uses exactly the preprocessing and Frama-C command of the authors' 2025 wrapper.
"""
from runpy import run_path
import sys
sys.path.insert(0,".")
w=run_path("racerf-sv.py")
mode,src=sys.argv[1:]
assert mode in ("under","over")
w["setup"]()
w["remove_if_exists"]("witness.graphml")
proc=w["run_racer_once"](w["check_sources"]([src]),["-machdep","gcc_x86_32","-cc-thread-approx="+mode])
print(proc.stdout)
sys.exit(proc.returncode)
