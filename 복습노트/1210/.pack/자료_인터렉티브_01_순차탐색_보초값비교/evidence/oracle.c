#include <stdio.h>

static int list[6];

static int seq_search2_traced(const char *name, int key, int low, int high) {
    int i;
    list[high + 1] = key;
    printf("CASE %s sentinel=%d\n", name, list[high + 1]);
    for (i = low; list[i] != key; i++) {
        printf("STEP %s i=%d val=%d\n", name, i, list[i]);
    }
    printf("STOP %s i=%d val=%d\n", name, i, list[i]);
    int ans = (i == (high + 1)) ? -1 : i;
    printf("RET %s ans=%d\n", name, ans);
    return ans;
}

int main(void) {
    const int base[5] = {9, 5, 8, 3, 7};
    const struct { const char *name; int key; } cases[4] = {
        {"default", 8},
        {"not_found", 2},
        {"found_first", 9},
        {"found_last", 7},
    };
    for (int c = 0; c < 4; c++) {
        for (int j = 0; j < 5; j++) list[j] = base[j];
        list[5] = 0;
        seq_search2_traced(cases[c].name, cases[c].key, 0, 4);
    }
    return 0;
}
