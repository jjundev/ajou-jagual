#include <stdio.h>

typedef struct { int index; int key; } itable;
static const int list[10] = {3, 9, 15, 22, 31, 55, 67, 88, 89, 91};
static const int n = 10;
static const itable index_list[3] = {{0, 3}, {3, 22}, {6, 67}};
static const int INDEX_SIZE = 3;

static int search_index_traced(const char *name, int key) {
    int i, low, high;
    if (key < list[0] || key > list[n - 1]) {
        printf("RET %s ans=-1 oob=1\n", name);
        return -1;
    }
    for (i = 0; i < INDEX_SIZE - 1; i++) {
        printf("IDX %s i=%d k0=%d k1=%d\n", name, i, index_list[i].key, index_list[i + 1].key);
        if (index_list[i].key <= key && index_list[i + 1].key > key) break;
    }
    if (i == INDEX_SIZE - 1) {
        low = index_list[i].index;
        high = n - 1;
    } else {
        low = index_list[i].index;
        high = index_list[i + 1].index - 1;
    }
    printf("RANGE %s i=%d low=%d high=%d\n", name, i, low, high);
    for (int k = low; k <= high; k++) {
        printf("SCAN %s k=%d val=%d\n", name, k, list[k]);
        if (list[k] == key) {
            printf("RET %s ans=%d oob=0\n", name, k);
            return k;
        }
    }
    printf("RET %s ans=-1 oob=0\n", name);
    return -1;
}

int main(void) {
    search_index_traced("default", 55);
    search_index_traced("last_block", 88);
    search_index_traced("out_of_range", 1);
    search_index_traced("in_block_miss", 40);
    return 0;
}
