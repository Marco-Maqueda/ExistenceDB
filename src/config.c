#include "config.h"

PageInfo available_pages[] = {
    { 1024ULL * 1024 * 1024 }, // 1GB
    { 2ULL * 1024 * 1024 },    // 2MB
    { 4096 }                   // 4KB
};

PageList PAGE_LIST = {
    .pages = available_pages,
    .page_count = sizeof(available_pages) / sizeof(PageInfo)
};