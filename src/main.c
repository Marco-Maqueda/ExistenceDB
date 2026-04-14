#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include "config.h"

// For testing: track what we actually got
typedef struct {
    void *ptr;
    size_t size;
} AllocTracker;

bool init(size_t core_size, AllocTracker *results, size_t *count) {
    size_t allocated_size = 0;
    size_t remaining_size = core_size;
    *count = 0;

    printf("Target Core Size: %zu bytes\n", core_size);
    printf("-----------------------------------\n");

    while (allocated_size < core_size) {
        bool allocated_in_pass = false;

        for (size_t i = 0; i < PAGE_LIST.page_count; i++) {
            size_t p_size = PAGE_LIST.pages[i].size;

            if (remaining_size + MEM_WASTE_INIT >= p_size) {
                // Dynamic HugePage Flag Logic
                int mmap_flags = MAP_PRIVATE | MAP_ANONYMOUS | MAP_LOCKED | MAP_POPULATE;
                if (p_size > 4096) {
                    int huge_shift = __builtin_ctzll(p_size) << MAP_HUGE_SHIFT;
                    mmap_flags |= (MAP_HUGETLB | huge_shift);
                }

                void *p_slab = mmap(NULL, p_size, PROT_READ | PROT_WRITE, mmap_flags, -1, 0);

                if (p_slab == MAP_FAILED) {
                    // If 1GB fails (common if not pre-allocated in sysfs), try next size
                    continue; 
                }

                // Success! Store it in our test tracker
                results[*count].ptr = p_slab;
                results[*count].size = p_size;
                (*count)++;

                allocated_size += p_size;
                remaining_size = (p_size > remaining_size) ? 0 : remaining_size - p_size;
                
                printf("Allocated Page: %10zu bytes at %p\n", p_size, p_slab);
                
                allocated_in_pass = true;
                break; 
            }
        }

        if (!allocated_in_pass) {
            printf("Failed to find a suitable page for remaining %zu bytes\n", remaining_size);
            return false;
        }
    }
    
    printf("-----------------------------------\n");
    printf("Total Core Allocated: %zu bytes\n", allocated_size);
    return true;
}

int main() {
    // Attempt to allocate a 1.2GB core
    size_t target = 1200ULL * 1024 * 1024;
    AllocTracker results[100]; // Buffer for test tracking
    size_t actual_pages = 0;

    if (init(target, results, &actual_pages)) {
        printf("Success! Verifying memory writeability...\n");
        for(size_t i = 0; i < actual_pages; i++) {
            // Write a byte to the start of each slab to prove it's mapped
            unsigned char *mem = (unsigned char *)results[i].ptr;
            mem[0] = 0xAA; 
        }
        printf("Verification complete. All pages writable.\n");
    } else {
        printf("Initialization failed.\n");
    }

    return 0;
}