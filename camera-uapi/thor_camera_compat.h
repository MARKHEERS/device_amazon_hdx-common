#ifndef THOR_CAMERA_COMPAT_H
#define THOR_CAMERA_COMPAT_H
/*
 * Qualcomm vendor-extension Camera API1 constants that older QCamera HAL code
 * (lineage-22.2) still references but that were removed from the Android 16
 * framework camera.h. thor's 7" front camera never emits these, so the values
 * are for compile only (guarded so any real definition wins).
 */
#ifndef CAMERA_CMD_HISTOGRAM_ON
#define CAMERA_CMD_HISTOGRAM_ON 1601
#endif
#ifndef CAMERA_CMD_HISTOGRAM_OFF
#define CAMERA_CMD_HISTOGRAM_OFF 1602
#endif
#ifndef CAMERA_CMD_HISTOGRAM_SEND_DATA
#define CAMERA_CMD_HISTOGRAM_SEND_DATA 1603
#endif
#ifndef CAMERA_CMD_METADATA_ON
#define CAMERA_CMD_METADATA_ON 1604
#endif
#ifndef CAMERA_CMD_METADATA_OFF
#define CAMERA_CMD_METADATA_OFF 1605
#endif
#ifndef CAMERA_MSG_META_DATA
#define CAMERA_MSG_META_DATA 0x20000
#endif
#ifndef CAMERA_META_DATA_FD
#define CAMERA_META_DATA_FD 0x0001
#endif
#ifndef CAMERA_META_DATA_ASD
#define CAMERA_META_DATA_ASD 0x100
#endif
#ifndef CAMERA_MSG_STATS_DATA
#define CAMERA_MSG_STATS_DATA 0x10000
#endif
#ifndef CAMERA_META_DATA_HDR
#define CAMERA_META_DATA_HDR 0x200
#endif
#ifndef CAMERA_FRAME_DATA_FD
#define CAMERA_FRAME_DATA_FD 1
#endif
#ifndef CAMERA_FRAME_DATA_HDR
#define CAMERA_FRAME_DATA_HDR 2
#endif
#endif /* THOR_CAMERA_COMPAT_H */
