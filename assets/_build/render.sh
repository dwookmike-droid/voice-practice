#!/bin/zsh
# SVG → PNG (헤드리스 Chrome). 사용: ./render.sh 입력.svg 출력.png 크기 [flat]
#   flat 을 주면 알파 채널을 없앤다(iOS 1024 아이콘용).
set -e
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
in="$1"; out="$2"; size="$3"; flat="$4"
tmp=$(mktemp -d)
abs=$(cd "$(dirname "$in")" && pwd)/$(basename "$in")
cat > "$tmp/r.html" <<EOF
<!doctype html><html><head><style>html,body{margin:0;background:transparent}img{display:block;width:${size}px;height:${size}px}</style></head>
<body><img src="file://${abs}"></body></html>
EOF
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --default-background-color=00000000 --allow-file-access-from-files \
  --window-size=${size},${size} --screenshot="$tmp/o.png" "file://$tmp/r.html" >/dev/null 2>&1
mkdir -p "$(dirname "$out")"
if [[ "$flat" == "flat" ]]; then
  magick "$tmp/o.png" -background white -alpha remove -alpha off "$out"
else
  cp "$tmp/o.png" "$out"
fi
rm -rf "$tmp"
