#define N 7
#define INF 999

void shortest_path(int weight[N][N], int v, int distance[N], int found[N])
{
    int u, z, cand, count;
    for (int w = 0; w < N; w++) {
        distance[w] = weight[v][w];
        found[w] = 0;
    }
    found[v] = 1;
    count = 1;
    while (count < N) {
        u = choose_min(distance, found);
        found[u] = 1;
        count++;
        for (z = 0; z < N; z++) {
            if (!found[z] && weight[u][z] < INF) {
                cand = distance[u] + weight[u][z];
                if (cand < distance[z])
                    distance[z] = cand;
            }
        }
    }
}
