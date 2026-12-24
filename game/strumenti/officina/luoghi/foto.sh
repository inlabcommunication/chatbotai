#!/bin/bash
# foto.sh luogo nodo ora out  x,y,z x,y,z fov ... (coordinate locali; corregge lo spostamento di vedi.mjs)
cd /home/user/chatbotai/game; L=$1; N=$2; ORA=$3; shift 3; MX=$(python3 -c "
import json;print(json.load(open('/opt/lavoro/luoghi/min.json')).get('$L$N',0))" 2>/dev/null)
while [ $# -ge 4 ]; do O=$1; A=$(python3 -c "a=[float(v) for v in '$2'.split(',')];a[0]-=$MX;print(','.join(map(str,a)))"); B=$(python3 -c "a=[float(v) for v in '$3'.split(',')];a[0]-=$MX;print(','.join(map(str,a)))")
node strumenti/vedi.mjs /opt/lavoro/luoghi/$O.png luoghi/$L#$N --ora $ORA --da "$A" --a "$B" --fov $4 --w ${W:-1100} --h ${H:-650} > /tmp/luoghi_$O.txt; R=$(cat /tmp/luoghi_$O.txt); echo "$O $R" | cut -c1-260; shift 4; done
