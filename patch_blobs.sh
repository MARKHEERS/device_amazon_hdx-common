#!/bin/bash
# Bake shim DT_NEEDED into PRODUCT_COPY vendor blobs (TARGET_LD_SHIM_LIBS only
# injects soong modules; these are plain copies so the wiring was a no-op).
set -u
BC=~/android/lineage/device/amazon/hdx-common/BoardConfigCommon.mk
V=~/android/lineage/vendor/amazon/hdx-common/proprietary
patched=0; already=0; missing=0
mapfile -t LINES < <(grep -oE '/system/vendor/[^|]+\|libshim[^ ]+' "$BC")
for entry in "${LINES[@]}"; do
  path="${entry%%|*}"
  libs="${entry##*|}"
  rel="${path#/system/}"          # vendor/bin/sensors.qcom
  blob="$V/$rel"
  if [ ! -f "$blob" ]; then echo "MISSING: $rel"; missing=$((missing+1)); continue; fi
  IFS=':' read -ra SHIMS <<< "$libs"
  did=0
  for lib in "${SHIMS[@]}"; do
    if readelf -d "$blob" 2>/dev/null | grep -q "\[$lib\]"; then
      already=$((already+1))
    else
      if patchelf --add-needed "$lib" "$blob" 2>/dev/null; then did=1; else echo "FAIL $rel ($lib)"; fi
    fi
  done
  [ $did -eq 1 ] && patched=$((patched+1))
done
echo "---- patched=$patched already-had=$already missing=$missing ----"
echo "== sensors.qcom NEEDED libshim =="; readelf -d "$V/vendor/bin/sensors.qcom" 2>/dev/null | grep -iE 'NEEDED.*libshim'
echo "== sensors.hdx.so NEEDED libshim =="; readelf -d "$V/vendor/lib/hw/sensors.hdx.so" 2>/dev/null | grep -iE 'NEEDED.*libshim'
echo "== libsensor1.so NEEDED libshim =="; readelf -d "$V/vendor/lib/libsensor1.so" 2>/dev/null | grep -iE 'NEEDED.*libshim'
