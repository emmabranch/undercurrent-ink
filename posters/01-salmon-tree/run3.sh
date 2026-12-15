set -e
cd /tmp/salmon
python3 tree3.py | grep -v "fan "
google-chrome --headless=new --no-sandbox --disable-gpu --virtual-time-budget=4000 --window-size=1200,1600 --dump-dom file:///tmp/salmon/tree3.html 2>/dev/null > dom3.html
google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=1200,1600 --virtual-time-budget=4000 --screenshot=/tmp/salmon/t3.png file:///tmp/salmon/tree3.html 2>/dev/null >/dev/null
python3 check3.py
