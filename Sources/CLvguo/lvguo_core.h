#ifndef LVGUO_CORE_H
#define LVGUO_CORE_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define LVGUO_CORE_ABI_VERSION 1u

typedef int (*LvguoAssetCallback)(
    const char *path,
    const uint8_t **out_ptr,
    size_t *out_len,
    const char **out_mime
);

typedef int (*LvguoNativePlayCallback)(
    const char *payload_json,
    char *out_buf,
    size_t out_cap
);

uint32_t lvguo_core_abi_version(void);
const char *lvguo_core_version(void);
char *lvguo_init(const char *config_json);
char *lvguo_call(const char *action, const char *params_json);
char *lvguo_start_http(const char *config_json);
void lvguo_media_revive(void);
void lvguo_free(char *ptr);

#ifdef __cplusplus
}
#endif

#endif
