#include <stdio.h>

static int interp_search_traced(const char *name, const int list[], int n, int key) {
    int low = 0, high = n - 1, pos, cmp = 0;
    while (low <= high && key >= list[low] && key <= list[high]) {
        if (list[high] == list[low]) {
            int ret = (list[low] == key) ? low : -1;
            printf("RET %s ans=%d cmp=%d\n", name, ret, cmp);
            return ret;
        }
        pos = low + (key - list[low]) * (high - low) / (list[high] - list[low]);
        cmp++;
        printf("PROBE %s low=%d high=%d pos=%d val=%d cmp=%d\n", name, low, high, pos, list[pos], cmp);
        if (list[pos] == key) {
            printf("RET %s ans=%d cmp=%d\n", name, pos, cmp);
            return pos;
        } else if (list[pos] < key) {
            low = pos + 1;
        } else {
            high = pos - 1;
        }
    }
    printf("RET %s ans=-1 cmp=%d\n", name, cmp);
    return -1;
}

static int binary_search_traced(const char *name, const int list[], int n, int key) {
    int low = 0, high = n - 1, pos, cmp = 0;
    while (low <= high) {
        pos = (low + high) / 2;
        cmp++;
        printf("PROBE %s low=%d high=%d pos=%d val=%d cmp=%d\n", name, low, high, pos, list[pos], cmp);
        if (list[pos] == key) {
            printf("RET %s ans=%d cmp=%d\n", name, pos, cmp);
            return pos;
        } else if (list[pos] < key) {
            low = pos + 1;
        } else {
            high = pos - 1;
        }
    }
    printf("RET %s ans=-1 cmp=%d\n", name, cmp);
    return -1;
}

int main(void) {
    const int uniform[10] = {3, 9, 15, 22, 31, 55, 67, 88, 89, 91};
    const int skewed[10] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 1000};
    interp_search_traced("default", uniform, 10, 55);
    binary_search_traced("binary_uniform", uniform, 10, 55);
    binary_search_traced("binary_miss", uniform, 10, 40);
    interp_search_traced("interp_skewed", skewed, 10, 8);
    return 0;
}
