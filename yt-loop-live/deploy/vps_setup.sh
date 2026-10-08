#!/usr/bin/env bash
# vps_setup.sh — provision a fresh Ubuntu 22.04/24.04 box as a loop streamer.
#
#   scp -r deploy/ root@YOUR_VPS:/tmp/ && ssh root@YOUR_VPS 'bash /tmp/deploy/vps_setup.sh'
#
# Then upload your NORMALIZED clips to /opt/yt-loop/normalized/ (normalize on
# your desktop where you have CPU to spare — a $6 VPS should only ever mux and
# push, never transcode a library).
set -euo pipefail

echo "==> installing ffmpeg"
apt-get update -qq
apt-get install -y -qq ffmpeg

echo "==> creating service user + layout"
id -u loop &>/dev/null || useradd --system --create-home --home-dir /opt/yt-loop --shell /usr/sbin/nologin loop
mkdir -p /opt/yt-loop/normalized
chown -R loop:loop /opt/yt-loop

echo "==> stream key file"
if [[ ! -f /etc/yt-loop.env ]]; then
  cat > /etc/yt-loop.env <<'EOF'
# Persistent key from YouTube Studio -> Go live -> Stream tab.
YT_STREAM_KEY=REPLACE_ME
EOF
fi
chmod 600 /etc/yt-loop.env
chown root:root /etc/yt-loop.env

echo "==> playlist builder"
cat > /opt/yt-loop/build_playlist.sh <<'EOF'
#!/usr/bin/env bash
# Rebuild playlist.txt in shuffled order from normalized/.
set -euo pipefail
cd /opt/yt-loop
find "$PWD/normalized" -maxdepth 1 -type f -name '*.mp4' -print0 \
  | shuf -z \
  | xargs -0 -I{} printf "file '%s'\n" "{}" > playlist.txt
echo "playlist.txt: $(wc -l < playlist.txt) clips"
EOF
chmod +x /opt/yt-loop/build_playlist.sh
chown loop:loop /opt/yt-loop/build_playlist.sh

echo "==> systemd unit"
cp "$(dirname "$0")/loopstream.service" /etc/systemd/system/loopstream.service
systemctl daemon-reload

echo "==> nightly reshuffle + bounce"
cat > /etc/cron.d/yt-loop-refresh <<'EOF'
0 4 * * * root /opt/yt-loop/build_playlist.sh >/dev/null 2>&1 && systemctl restart loopstream
EOF
chmod 644 /etc/cron.d/yt-loop-refresh

cat <<'DONE'

==> done. remaining steps:

  1. edit /etc/yt-loop.env  ->  set YT_STREAM_KEY
  2. upload normalized clips to /opt/yt-loop/normalized/
  3. /opt/yt-loop/build_playlist.sh
  4. systemctl enable --now loopstream
  5. journalctl -u loopstream -f

DONE
