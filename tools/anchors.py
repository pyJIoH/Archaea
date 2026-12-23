import json,glob,sys,os
d=sys.argv[1]; o={}
for p in glob.glob(d+'/*/anchors_*.json'): o.setdefault(os.path.basename(os.path.dirname(p)),{}).update(json.load(open(p)))
json.dump(o,open(sys.argv[2] if len(sys.argv)>2 else os.path.join(os.path.dirname(__file__),'../edit/src/anchors.json'),'w')); print({k:len(v) for k,v in o.items()})
