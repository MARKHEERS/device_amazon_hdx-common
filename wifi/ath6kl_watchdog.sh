#!/vendor/bin/sh
# ath6kl_watchdog.sh - Kindle Fire HDX (AR6004 Wi-Fi over HSIC), LineageOS 23.2. Fallback only.
# Android 16 build already has the two real fixes: no Hotspot 2.0 GAS frames are sent (ro.wifi.disable_hs20_gas, the
# known firmware-crash trigger) and wlan.ko loads with recovery_enable_mode=1 (driver restarts the firmware itself).
# This watchdog covers any crash those miss: on a NEW "Firmware crash detected" kernel line it waits 15 s; if the chip
# still cannot scan it turns Wi-Fi off, reloads wlan.ko, re-chowns fwpath for the Wi-Fi HAL and turns Wi-Fi back on.
# Runs as root (su domain, userdebug builds). Disable: setprop persist.vendor.hdx.wifi_watchdog 0
# Log: /data/local/tmp/ath6kl_watchdog.log (last 200 lines kept). Same logic as the LOS 16 version of 2026-11-19.
LOG=/data/local/tmp/ath6kl_watchdog.log
log() { echo "$(date '+%m-%d %H:%M:%S') $*" >> $LOG; tail -n 200 $LOG > $LOG.t && mv $LOG.t $LOG; }
last=$(dmesg | grep 'ath6kl: Firmware crash detected' | tail -n 1)
log "watchdog started; last crash line: ${last:-none}"
while true; do
  sleep 5
  cur=$(dmesg | grep 'ath6kl: Firmware crash detected' | tail -n 1)
  if [ -n "$cur" ] && [ "$cur" != "$last" ]; then
    log "firmware crash seen: $cur"
    sleep 15
    last=$cur
    if iw dev wlan0 scan 2>/dev/null | grep -q '^BSS '; then log "chip recovered by itself - no reload"; continue; fi
    was_on=$(settings get global wifi_on)
    svc wifi disable; sleep 4
    rmmod wlan; log "rmmod rc=$?"; sleep 2
    insmod /vendor/lib/modules/wlan.ko recovery_enable_mode=1; log "insmod rc=$?"
    sleep 2
    chown wifi:wifi /sys/module/wlan/parameters/fwpath
    restorecon /sys/module/wlan/parameters/fwpath
    sleep 6
    [ "$was_on" = "0" ] || svc wifi enable
    log "reload done (wifi_on was $was_on)"
    sleep 20
    last=$(dmesg | grep 'ath6kl: Firmware crash detected' | tail -n 1)
  fi
done
