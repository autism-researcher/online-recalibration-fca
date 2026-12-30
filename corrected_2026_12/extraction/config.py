"""Folders used by the extraction scripts. Set them with environment variables; nothing is hard-coded.

FCA_PACKED    folder with the packed files written by pack_ngsim.py and pack_highd_waymo.py (default ./packed)
FCA_WORK      folder for intermediate files and the finished per-step streams          (default ./work)
FCA_FEATURES  folder that contains the base feature package `src` of the companion work (default ./features);
              it is not part of this repository and is available from the corresponding author on request
"""
import json,os,sys
PACKED=os.path.join(os.environ.get('FCA_PACKED','packed'),'')
WORK=os.path.join(os.environ.get('FCA_WORK','work'),'')
FEATURES=os.environ.get('FCA_FEATURES','features')
WEIGHTS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','analysis','carla_weights.json')
sys.path.insert(0,FEATURES); os.makedirs(WORK,exist_ok=True)
def weights(): return json.load(open(WEIGHTS,encoding='utf-8-sig'))
