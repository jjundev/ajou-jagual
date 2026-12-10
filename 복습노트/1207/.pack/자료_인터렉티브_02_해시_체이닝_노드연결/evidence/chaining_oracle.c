#include <stdio.h>
#include <stdlib.h>

#define M 7

typedef struct Node {
    int id;
    int key;
    struct Node *link;
} Node;

static void run_case(const char *name, const int *keys, int n) {
    Node *ht[M] = { NULL };
    printf("CASE %s\n", name);
    for (int i = 0; i < n; ++i) {
        int key = keys[i];
        int idx = key % M;
        Node *node = (Node *)malloc(sizeof(Node));
        if (!node) exit(1);
        node->id = i + 1;
        node->key = key;
        node->link = NULL;
        if (ht[idx] == NULL) {
            ht[idx] = node;
            printf("ATTACH head bucket=%d node=n%d key=%d\n", idx, node->id, key);
        } else {
            Node *cur = ht[idx];
            while (cur->link != NULL) {
                printf("WALK bucket=%d from=n%d to=n%d\n", idx, cur->id, cur->link->id);
                cur = cur->link;
            }
            cur->link = node;
            printf("ATTACH tail bucket=%d tail=n%d node=n%d key=%d\n", idx, cur->id, node->id, key);
        }
    }
    for (int b = 0; b < M; ++b) {
        printf("BUCKET %d", b);
        Node *cur = ht[b];
        while (cur != NULL) {
            printf(" n%d:%d", cur->id, cur->key);
            Node *next = cur->link;
            free(cur);
            cur = next;
        }
        printf("\n");
    }
}

int main(void) {
    const int lecture[5] = {8, 1, 9, 6, 13};
    const int same_bucket[3] = {8, 1, 15};
    run_case("default", lecture, 5);
    run_case("same-bucket", same_bucket, 3);
    return 0;
}
