#include <stdio.h>

#define N 7
#define INF 999

static int choose_min(const int distance[N], const int found[N])
{
    int u = -1, best = INF + 1;
    for (int i = 0; i < N; i++) {
        if (!found[i] && distance[i] < best) {
            best = distance[i];
            u = i;
        }
    }
    return u;
}

static void shortest_path(int weight[N][N], int v, int distance[N], int found[N])
{
    int u, z, cand, count;
    for (int w = 0; w < N; w++) {
        distance[w] = weight[v][w];
        found[w] = 0;
        printf("W distance.%d %d\n", w, distance[w]);
        printf("W found.%d 0\n", w);
    }
    found[v] = 1;
    printf("W found.%d 1\n", v);
    count = 1;
    printf("W f.count %d\n", count);
    while (count < N) {
        u = choose_min(distance, found);
        printf("R distance.%d %d\n", u, distance[u]);
        printf("W f.u %d\n", u);
        found[u] = 1;
        printf("W found.%d 1\n", u);
        count++;
        printf("W f.count %d\n", count);
        for (z = 0; z < N; z++) {
            if (!found[z] && weight[u][z] < INF) {
                printf("W f.z %d\n", z);
                printf("R distance.%d %d\n", u, distance[u]);
                cand = distance[u] + weight[u][z];
                printf("W f.cand %d\n", cand);
                printf("R distance.%d %d\n", z, distance[z]);
                if (cand < distance[z]) {
                    distance[z] = cand;
                    printf("W distance.%d %d\n", z, distance[z]);
                }
            }
        }
    }
}

int main(void)
{
    int weight[N][N] = {
        {0, 7, INF, INF, 3, 10, INF},
        {7, 0, 4, 10, 2, 6, INF},
        {INF, 4, 0, 2, INF, INF, INF},
        {INF, 10, 2, 0, 11, 9, 4},
        {3, 2, INF, 11, 0, INF, 5},
        {10, 6, INF, 9, INF, 0, INF},
        {INF, INF, INF, 4, 5, INF, 0},
    };
    const char *names[3] = {"default", "start4", "start2"};
    const int starts[3] = {0, 4, 2};
    for (int c = 0; c < 3; c++) {
        int distance[N], found[N];
        printf("CASE %s\n", names[c]);
        shortest_path(weight, starts[c], distance, found);
        printf("FINAL");
        for (int i = 0; i < N; i++) printf(" %d", distance[i]);
        printf("\n");
    }
    return 0;
}
