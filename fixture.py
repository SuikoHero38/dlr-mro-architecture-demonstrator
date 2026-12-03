"""Minimal, explicitly synthetic inventory; executes real MOCA with no external LCIA data.
This is a software verification fixture, not an aircraft LCA or DLR test dataset.
"""
import os
from pathlib import Path
import brightway2 as bw

def main():
    location = Path(os.environ["BRIGHTWAY2_DIR"]).resolve()
    if location not in Path(bw.projects.dir).resolve().parents:
        raise RuntimeError("Brightway storage isolation not confirmed")
    if "moca_test_project" in bw.projects:
        raise RuntimeError("Refuse to overwrite existing fixture")
    bw.projects.set_current("moca_test_project")
    bio=("biosphere3","emission")
    fg=("foreground","fg_activity_0")
    bg=("background","bg_activity_0")
    bw.Database("biosphere3").write({bio:{"name":"Synthetic emission","unit":"kg","type":"emission","categories":("air",)}})
    bw.Database("background").write({bg:{"name":"Synthetic upstream process","unit":"kg","type":"process","exchanges":[
        {"input":bg,"amount":1.0,"type":"production","uncertainty type":1},
        {"input":bio,"amount":2.0,"type":"biosphere","uncertainty type":4,"minimum":1.0,"maximum":3.0}]}})
    bw.Database("foreground").write({fg:{"name":"Synthetic demand","unit":"kg","type":"process","exchanges":[
        {"input":fg,"amount":1.0,"type":"production","uncertainty type":1},
        {"input":bg,"amount":1.0,"type":"technosphere","uncertainty type":1}]}})
    method=("Synthetic verification","climate change","fixture only")
    bw.Method(method).register(unit="kg CO2-eq")
    bw.Method(method).write([(bio,3.0)])
    print("Synthetic verification fixture created (not DLR scientific dataset).")

if __name__=="__main__":
    main()
