#!/bin/zsh
# 用 Chrome headless 把 src/pNN.html 渲染成 slides-zh/pNN.jpg（1280×720）
# 用法：zsh render.sh [p08 p34 ...]（不带参数则渲染全部）
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
pages=("$@"); [[ ${#pages} -eq 0 ]] && pages=(${(f)"$(ls src/p*.html | xargs -n1 basename | sed 's/\.html$//')"})
for p in $pages; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --window-size=1280,720 --virtual-time-budget=2000 --screenshot="$PWD/$p.png" "file://$PWD/src/$p.html" 2>/dev/null
  sips -s format jpeg -s formatOptions 85 "$p.png" --out "$p.jpg" >/dev/null && rm "$p.png"
  echo "渲染: slides-zh/$p.jpg"
done
