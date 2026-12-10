#include <stdio.h>
#include <string.h>

#define M 7
#define C 5
#define EMPTY -1

static int probe_pos(int home, int i, int step, const char *method) {
    if (strcmp(method, "linear") == 0) return (home + i) % M;
    if (strcmp(method, "quadratic") == 0) return (home + i * i) % M;
    return (home + i * step) % M;
}

static void run_case(const char *id, const int *keys, int n, const char *method) {
    int ht[M];
    for (int j = 0; j < M; ++j) ht[j] = EMPTY;
    int collisions = 0;

    printf("CASE %s\n", id);
    for (int k = 0; k < n; ++k) {
        int key = keys[k];
        int home = key % M;
        int i = 0;
        int step = (strcmp(method, "double") == 0) ? (C - (key % C)) : 1;
        printf("KEY %d home=%d step=%d\n", key, home, step);
        while (i < M) {
            int pos = probe_pos(home, i, step, method);
            int cur = ht[pos];
            printf("PROBE key=%d i=%d pos=%d val=%d\n", key, i, pos, cur);
            if (cur == EMPTY) {
                ht[pos] = key;
                printf("STORE key=%d pos=%d ht=%d,%d,%d,%d,%d,%d,%d col=%d\n",
                       key, pos, ht[0], ht[1], ht[2], ht[3], ht[4], ht[5], ht[6], collisions);
                break;
            }
            collisions += 1;
            i += 1;
            printf("COLLISION key=%d i=%d col=%d\n", key, i, collisions);
        }
    }
    printf("FINAL %s ht=%d,%d,%d,%d,%d,%d,%d col=%d\n",
           id, ht[0], ht[1], ht[2], ht[3], ht[4], ht[5], ht[6], collisions);
}

int main(void) {
    const int lecture[5] = {8, 1, 9, 6, 13};
    const int cluster[4] = {6, 13, 20, 27};
    run_case("default", lecture, 5, "linear");
    run_case("lecture-double", lecture, 5, "double");
    run_case("cluster-linear", cluster, 4, "linear");
    run_case("cluster-quadratic", cluster, 4, "quadratic");
    return 0;
}
