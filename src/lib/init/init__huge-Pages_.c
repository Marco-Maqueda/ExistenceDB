/*
USED FLAGS
    "mem-max"
    "mem-min"
    "alloc-policy"
    "overcommit-hugepages"

    "_page-pool-size"
*/


/**
 * @brief Computes the sum of two integers.
 *
 * @param a The first integer.
 * @param b The second integer.
 * @return The sum of a and b.
 */
bool init(size_t core_size, AllocTracker *results, size_t *count) {
    size_t allocated_size = 0;
    size_t remaining_size = core_size;
    *count = 0;