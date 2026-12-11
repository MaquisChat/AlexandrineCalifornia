#!/usr/bin/env python3
"""Validate and build Stage 0 GIS/Blender assets; stage the same JSON for Unreal.

This does not compile Unreal. Run the commands in unreal/README.md on a machine
with the engine and appropriate C++ toolchain to validate that part.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from scene_contract import load_scene, source_digest

ROOT = Path(__file__).resolve().parents[1]


def run_logged(command, logfile, environment=None):
    print("Running " + Path(command[0]).name + " → " + str(logfile), flush=True)
    started = time.monotonic()
    with logfile.open("w",encoding="utf-8") as stream:
        result = subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,env=environment)
    if result.returncode:
        tail=logfile.read_text(encoding="utf-8",errors="replace")[-3500:]
        raise RuntimeError(f"Command exited {result.returncode}; log: {logfile}\n{tail}")
    return {"executable":command[0],"return_code":result.returncode,"elapsed_seconds":round(time.monotonic()-started,2)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=ROOT/"data/highland_stage0.json")
    parser.add_argument("--output",type=Path,default=ROOT/"build/highland")
    parser.add_argument("--qgis-python",default=sys.executable,help="Interpreter with PyQGIS available")
    parser.add_argument("--blender",default=shutil.which("blender") or "blender")
    parser.add_argument("--skip-qgis",action="store_true")
    parser.add_argument("--skip-blender",action="store_true")
    parser.add_argument("--render",action="store_true",help="Render overview and driver view with Blender")
    parser.add_argument("--validate-only",action="store_true",help="Check schema and provenance without writing files")
    args=parser.parse_args()
    scene_path=args.input.resolve(); output=args.output.resolve()
    scene=load_scene(scene_path,ROOT/"research/sources.csv")
    print(f"Validated {scene['scene_id']}: {len(scene['primitives'])} explicitly provisional primitives.",flush=True)
    if args.validate_only: return 0
    output.mkdir(parents=True,exist_ok=True)
    target=ROOT/"unreal/Content/Prototype/highland_stage0.json"
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.resolve()!=scene_path: shutil.copyfile(scene_path,target)
    manifest={"scene_id":scene["scene_id"],"input_sha256":source_digest(scene_path),
              "unreal_json_sha256":source_digest(target),"historical_accuracy":"provisional synthetic geometry",
              "unreal_compiled":False,"unreal_runtime_tested":False,"steps":{}}
    if not args.skip_qgis:
        env=os.environ.copy();env.setdefault("QT_QPA_PLATFORM","offscreen")
        runtime=output/"qt_runtime";runtime.mkdir(exist_ok=True,mode=0o700)
        env["XDG_RUNTIME_DIR"]=str(runtime)
        manifest["steps"]["qgis"]=run_logged([
            args.qgis_python,str(ROOT/"tools/qgis_blockout.py"),"--input",str(scene_path),"--output",str(output)
        ],output/"qgis.log",env)
    if not args.skip_blender:
        command=[args.blender,"--background","--threads","4","--python-exit-code","1",
                 "--python",str(ROOT/"tools/blender_blockout.py"),"--","--input",str(scene_path),"--output",str(output)]
        if args.render: command += ["--render","--render-driver"]
        manifest["steps"]["blender"]=run_logged(command,output/"blender.log")
    manifest["skipped"]=(["qgis"] if args.skip_qgis else [])+(["blender"] if args.skip_blender else [])
    (output/"build_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(f"Assets generated in {output}. Unreal JSON synchronized; engine build remains unverified.")
    return 0


if __name__=="__main__":
    try: raise SystemExit(main())
    except (ValueError,RuntimeError,OSError) as exc:
        print(f"Build failed: {exc}",file=sys.stderr)
        raise SystemExit(1)
