void heap_sort(element a[], int n)
{
    int i;
    HeapType h;
    init(&h);
    for (i = 0; i < n; i++) {
        insert_max_heap(&h, a[i]);
    }
    for (i = n - 1; i >= 0; i--) {
        a[i] = delete_max_heap(&h);
    }
}
void insert_max_heap(HeapType *h, element item)
{
    int pos = ++(h->heap_size);
    h->heap[pos] = item;
    while (pos > 1 && h->heap[pos].key > h->heap[pos / 2].key) {
        element tmp = h->heap[pos];
        h->heap[pos] = h->heap[pos / 2];
        h->heap[pos / 2] = tmp;
        pos /= 2;
    }
}
element delete_max_heap(HeapType *h)
{
    element item = h->heap[1];
    h->heap[1] = h->heap[(h->heap_size)--];
    int pos = 1;
    while (pos * 2 <= h->heap_size) {
        int child = pos * 2;
        if (child < h->heap_size && h->heap[child + 1].key > h->heap[child].key)
            child++;
        if (h->heap[pos].key >= h->heap[child].key)
            break;
        element tmp = h->heap[pos];
        h->heap[pos] = h->heap[child];
        h->heap[child] = tmp;
        pos = child;
    }
    return item;
}
