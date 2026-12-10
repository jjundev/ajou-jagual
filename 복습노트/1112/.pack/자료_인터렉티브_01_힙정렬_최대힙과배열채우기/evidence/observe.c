#include <stdio.h>
#define MAX_ELEMENT 200

typedef struct {
    int key;
} element;

typedef struct {
    element heap[MAX_ELEMENT];
    int heap_size;
} HeapType;

static void init(HeapType *h)
{
    h->heap_size = 0;
    printf("WRITE h.size %d\n", h->heap_size);
}

static void insert_max_heap(HeapType *h, element item)
{
    int pos = ++(h->heap_size);
    printf("WRITE h.size %d\n", h->heap_size);
    h->heap[pos] = item;
    printf("WRITE h.%d %d\n", pos, item.key);
    while (pos > 1 && h->heap[pos].key > h->heap[pos / 2].key) {
        element tmp = h->heap[pos];
        h->heap[pos] = h->heap[pos / 2];
        printf("WRITE h.%d %d\n", pos, h->heap[pos].key);
        h->heap[pos / 2] = tmp;
        printf("WRITE h.%d %d\n", pos / 2, h->heap[pos / 2].key);
        pos /= 2;
    }
}

static element delete_max_heap(HeapType *h)
{
    element item = h->heap[1];
    h->heap[1] = h->heap[(h->heap_size)--];
    printf("WRITE h.1 %d\n", h->heap[1].key);
    printf("WRITE h.size %d\n", h->heap_size);
    int pos = 1;
    while (pos * 2 <= h->heap_size) {
        int child = pos * 2;
        if (child < h->heap_size && h->heap[child + 1].key > h->heap[child].key)
            child++;
        if (h->heap[pos].key >= h->heap[child].key)
            break;
        element tmp = h->heap[pos];
        h->heap[pos] = h->heap[child];
        printf("WRITE h.%d %d\n", pos, h->heap[pos].key);
        h->heap[child] = tmp;
        printf("WRITE h.%d %d\n", child, h->heap[child].key);
        pos = child;
    }
    return item;
}

static void heap_sort(element a[], int n)
{
    int i;
    HeapType h;
    init(&h);
    for (i = 0; i < n; i++) {
        insert_max_heap(&h, a[i]);
    }
    for (i = n - 1; i >= 0; i--) {
        a[i] = delete_max_heap(&h);
        printf("WRITE a.%d %d\n", i, a[i].key);
    }
}

static void run_case(const char *name, const int vals[5])
{
    element a[5];
    for (int i = 0; i < 5; i++) a[i].key = vals[i];
    printf("CASE %s\n", name);
    heap_sort(a, 5);
    printf("FINAL %d %d %d %d %d\n", a[0].key, a[1].key, a[2].key, a[3].key, a[4].key);
}

int main(void)
{
    const int note[5] = {1, 23, 7, 8, 20};
    const int ascending[5] = {5, 10, 15, 20, 25};
    const int descending[5] = {25, 20, 15, 10, 5};
    const int equal[5] = {10, 10, 5, 10, 5};
    run_case("default", note);
    run_case("ascending", ascending);
    run_case("descending", descending);
    run_case("equal", equal);
    return 0;
}
