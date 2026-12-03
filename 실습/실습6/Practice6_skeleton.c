#define _CRT_SECURE_NO_WARNINGS

#include <stdio.h>

#define MAX_INTERVALS 100

typedef struct
{
    int start;
    int end;
} Interval;

static int merge_intervals(const Interval intervals[], int count, Interval merged[]);
int total_alarm_time(const Interval intervals[], int count);

void sort_by_start(Interval intervals[], int count);

static int merge_intervals(const Interval intervals[], int count, Interval merged[])
{
    int merged_count = 0;

    for (int i = 0; i < count; i++)
    {
        if (merged_count == 0 || intervals[i].start > merged[merged_count - 1].end)
        {
            merged[merged_count] = intervals[i];
            merged_count++;
        }
        else if (intervals[i].end > merged[merged_count - 1].end)
        {
            merged[merged_count - 1].end = intervals[i].end;
        }
    }

    return merged_count;
}

int total_alarm_time(const Interval intervals[], int count)
{
    Interval merged[MAX_INTERVALS];
    int merged_count = merge_intervals(intervals, count, merged);
    int total = 0;

    for (int i = 0; i < merged_count; i++)
    {
        total += merged[i].end - merged[i].start;
    }
    return total;
}

void sort_by_start(Interval intervals[], int count)
{
    /* 아직 정렬되지 않은 구간에서 시작 시각이 가장 빠른 항목을 찾아
     * 그 구간의 맨 앞 항목과 교환한다. 교환할 때는 구조체 전체를 옮긴다.
     * 위치가 확정된 항목은 제외하고, 다음 위치부터 같은 과정을 반복한다.
     */
}

int main(void)
{
    Interval intervals[MAX_INTERVALS];
    int count;

    if (scanf("%d", &count) != 1 || count < 1 || count > MAX_INTERVALS)
    {
        puts("INPUT_ERROR");
        return 1;
    }

    for (int i = 0; i < count; i++)
    {
        if (scanf("%d %d", &intervals[i].start, &intervals[i].end) != 2 ||
            intervals[i].start < 0 ||
            intervals[i].start >= intervals[i].end ||
            intervals[i].end > 10000)
        {
            puts("INPUT_ERROR");
            return 1;
        }
    }

    sort_by_start(intervals, count);
    printf("%d\n", total_alarm_time(intervals, count));
    return 0;
}

/*
4
8 12
2 6
5 9
15 17
*/
