cd /opt/lavoro/suoni/grezzi; for f in *.wav; do echo "${f%.wav} $(ffprobe -v error -show_entries stream=duration,channels -of csv=p=0 $f)"; done
