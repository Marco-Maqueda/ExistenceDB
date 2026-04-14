#ifndef CONFIG_H
#define CONFIG_H

#include <stddef.h>

typedef struct {
    size_t size;
} PageInfo;

typedef struct {
    PageInfo *pages;
    size_t page_count;
} PageList;

// Constants for the simulation
#define MEM_WASTE_INIT 1024 * 1024      // 1MB allowed waste
#define DESTRUCTION_MODE 0              // 0 for disabled, 1 for enabled

extern PageList PAGE_LIST;

#endif