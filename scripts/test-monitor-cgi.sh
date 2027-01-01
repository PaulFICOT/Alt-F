#!/bin/bash
# Test only the monitor CGI and cookie logic in a private directory.
set -eu
src="$(cd "$(dirname "$0")/../customroot/usr/www/cgi-bin" && pwd)"
dir=$(mktemp -d)
cd "$dir"
export PATH="$dir:$PATH"
sed "s|/tmp/cookie|$dir/cookie|g; s|/etc/misc.conf|/dev/null|g" "$src/common.sh" >common.sh
sed 's|/usr/sbin/altf-monitor|./fake-monitor|' "$src/monitor.cgi" >test.cgi
printf '%s\n' '#!/bin/sh' 'echo "range=$2"' >fake-monitor
chmod +x fake-monitor
echo test-session >cookie
touch -d '5 minutes ago' cookie
before=$(stat -c %Y cookie)
export QUERY_STRING=range=3600 HTTP_COOKIE=''
bash test.cgi | grep '403 Forbidden'
HTTP_COOKIE=ALTFID=wrong bash test.cgi | grep '403 Forbidden'
export HTTP_COOKIE=ALTFID=test-session
bash test.cgi | grep 'range=3600'
test "$before" = "$(stat -c %Y cookie)"
QUERY_STRING=range=42 bash test.cgi | grep '400 Bad Request'
touch -d '32 minutes ago' cookie
bash test.cgi | grep '403 Forbidden'
test -f cookie
echo 'Passive authentication and range tests passed'
