#!/bin/bash
# foglio.sh uscita nome... : davanti e dietro
cd /home/user/chatbotai/game; u=$1; shift; V=$(python3 -c "
import sys,json
print(json.dumps([dict(pacco='auto/'+n,az=a,y=1.6) for n in sys.argv[1:] for a in (38,142)]))" "$@"); node strumenti/blender/mezzi_foto.mjs $u "$V" ${W:-620} ${H:-380} ${C:-4}
