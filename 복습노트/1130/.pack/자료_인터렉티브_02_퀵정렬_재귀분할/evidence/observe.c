#include <stdio.h>

#define SWAP(x, y, t) ((t) = (x), (x) = (y), (y) = (t))

static int partition(int list[], int left, int right)
{
    int pivot, temp;
    int low, high;
    low = left;
    high = right + 1;
    pivot = list[left];
    do {
        do
            low++;
        while (low <= right && list[low] < pivot);
        do
            high--;
        while (high >= left && list[high] > pivot);
        if (low < high)
            SWAP(list[low], list[high], temp);
    } while (low < high);
    SWAP(list[left], list[high], temp);
    return high;
}

static void quick_sort(int list[], int left, int right)
{
    if (left < right) {
        int q = partition(list, left, right);
        printf("Q %d %d %d\n", left, right, q);
        quick_sort(list, left, q - 1);
        quick_sort(list, q + 1, right);
    }
}

int main(void)
{
    int cases[3][9] = {
        {5, 3, 8, 4, 9, 1, 6, 2, 7},
        {1, 2, 3, 4, 5, 6, 7, 8, 9},
        {5, 2, 1, 3, 4, 8, 6, 7, 9},
    };
    const char *names[3] = {"default", "sorted", "balanced"};
    for (int c = 0; c < 3; c++) {
        printf("CASE %s\n", names[c]);
        quick_sort(cases[c], 0, 8);
        printf("FINAL");
        for (int i = 0; i < 9; i++) printf(" %d", cases[c][i]);
        printf("\n");
    }
    return 0;
}
