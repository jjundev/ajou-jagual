#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

enum { LENGTH = 8, BASE = 10 };

struct bucket {
    int values[LENGTH];
    int head;
    int tail;
};

static void record(int line, int place, int out, int digit, int value,
                   const int list[LENGTH], const struct bucket buckets[BASE])
{
    printf("%d %d %d %d %d", line, place, out, digit, value);
    for (int i = 0; i < LENGTH; ++i)
        printf(" %d", list[i]);
    for (int b = 0; b < BASE; ++b) {
        const struct bucket *bucket = &buckets[b];
        printf(" %d", bucket->tail - bucket->head);
        for (int i = bucket->head; i < bucket->tail; ++i)
            printf(" %d", bucket->values[i]);
    }
    putchar('\n');
}

static void radix_sort(int list[LENGTH], int lifo)
{
    struct bucket buckets[BASE] = {0};
    int out = 0;
    record(0, 1, out, -1, -1, list, buckets);
    for (int place = 1; place <= 10; place *= 10) {
        for (int digit = 0; digit < BASE; ++digit)
            buckets[digit].head = buckets[digit].tail = 0;
        record(2, place, out, -1, -1, list, buckets);
        for (int i = 0; i < LENGTH; ++i) {
            int value = list[i];
            record(3, place, out, -1, value, list, buckets);
            int digit = value / place % BASE;
            record(4, place, out, digit, value, list, buckets);
            struct bucket *bucket = &buckets[digit];
            assert(bucket->tail < LENGTH);
            bucket->values[bucket->tail++] = value;
            record(5, place, out, digit, value, list, buckets);
        }
        out = 0;
        record(6, place, out, -1, -1, list, buckets);
        for (int digit = 0; digit < BASE; ++digit) {
            struct bucket *bucket = &buckets[digit];
            record(7, place, out, digit, -1, list, buckets);
            while (bucket->head < bucket->tail) {
                int value = bucket->values[lifo ? bucket->tail - 1 : bucket->head];
                record(9, place, out, digit, value, list, buckets);
                if (lifo)
                    --bucket->tail;
                else
                    ++bucket->head;
                record(9, place, out, digit, value, list, buckets);
                assert(out < LENGTH);
                list[out] = value;
                record(10, place, out, digit, value, list, buckets);
                ++out;
                record(11, place, out, digit, value, list, buckets);
            }
        }
        assert(out == LENGTH);
        record(12, place, out, -1, -1, list, buckets);
    }
    record(13, 10, out, -1, -1, list, buckets);
}

int main(int argc, char **argv)
{
    assert(argc == LENGTH + 2);
    int list[LENGTH];
    for (int i = 0; i < LENGTH; ++i) {
        list[i] = atoi(argv[i + 2]);
        assert(list[i] >= 0 && list[i] <= 99);
    }
    radix_sort(list, atoi(argv[1]));
}
