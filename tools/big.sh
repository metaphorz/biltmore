#!/bin/sh
# big.sh set(ext|int) nnn [width] : fetch one photo at a large size (thumbnail host, standard widths) into ref/photos/big/
cd "$(dirname "$0")/.."; s=$1; n=$2; w=${3:-3840}
U=$(awk -F'\t' -v n="$n" '$1==n{print $5}' ref/photos/$s/index.tsv | sed 's/?.*//')
p=${U#*/commons/}; name=${p##*/}
o=ref/photos/big/$s$n.jpg
curl -s -f -L -m 100 -A "house-model-research/1.0 (personal non-commercial study)" -o $o -w "%{http_code} %{size_download}\n" "https://thumb.wikimedia.org/wikipedia/commons/thumb/$p/${w}px-$name"
