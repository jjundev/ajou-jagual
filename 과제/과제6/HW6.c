#define _CRT_SECURE_NO_WARNINGS

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_PROCESSES 8
#define MAX_INTERRUPTS 16
#define MAX_STACK_SIZE 16
#define MAX_QUEUE_SIZE (MAX_PROCESSES + 1)

#define QUANTUM 2
#define MAX_DURATION 10
#define MAX_ARRIVAL_TIME 1000
#define MAX_SIMULATION_TICKS                                                   \
  (MAX_ARRIVAL_TIME + (MAX_PROCESSES + MAX_INTERRUPTS) * MAX_DURATION)

typedef enum { IDLE, PROCESS, INTERRUPT } TaskType;

typedef struct {
  TaskType kind;
  int id;
  int remaining;
  int quantum_left;
} Context;

const Context IDLE_CONTEXT = {IDLE, 0, 0, 0};

typedef struct {
  Context queue[MAX_QUEUE_SIZE];
  int front, rear;
} ReadyQueue;

typedef struct {
  Context stack[MAX_STACK_SIZE];
  int top;
} ContextStack;

typedef struct {
  ReadyQueue ready;
  ContextStack suspended;
  Context current;
  int tick;
  int finished_processes;
  int finished_interrupts;
} Scheduler;

typedef struct {
  int arrival_time;
  int id;
  int duration;
} InterruptEvent;

#define MAX_SORT_EVENTS 2048
#define RANDOM_TRIALS 10
#define BENCHMARK_SEED 6u

typedef unsigned long long ComparisonCount;

typedef struct {
  ComparisonCount quick;
  ComparisonCount bubble;
  ComparisonCount merge;
} SortCounts;

/* Reused from HW3 */
void init_queue(ReadyQueue *q);
int is_empty_queue(const ReadyQueue *q);
int is_full_queue(const ReadyQueue *q);
int enqueue(ReadyQueue *q, Context value);
Context dequeue(ReadyQueue *q);
void init_stack(ContextStack *s);
int is_empty_stack(const ContextStack *s);
int is_full_stack(const ContextStack *s);
int push(ContextStack *s, Context value);
Context pop(ContextStack *s);
void select_process(Scheduler *s);
void start_interrupt(Scheduler *s, InterruptEvent event);
void finish_tick(Scheduler *s);
int execute_tick(Scheduler *s);
static int run_scheduler(const Context processes[], int process_count,
                         const InterruptEvent interrupts[],
                         int interrupt_count);

/* New in HW6 */
static int earlier(int first, int second, ComparisonCount *count);
static void swap_events(InterruptEvent events[], int first, int second);
void bubble_sort(InterruptEvent events[], int size, ComparisonCount *count);
int same_event(InterruptEvent first, InterruptEvent second);
static int read_events(InterruptEvent events[], int size);
static int sort_and_print(InterruptEvent events[], int size);
static int run_simulation(void);
static void shuffle_events(InterruptEvent events[], int size);
static int run_benchmark(void);

int partition_events(InterruptEvent events[], int left, int right,
                     ComparisonCount *count);
void quick_sort(InterruptEvent events[], int left, int right,
                ComparisonCount *count);
void merge_events(InterruptEvent events[], InterruptEvent buffer[], int left,
                  int mid, int right, ComparisonCount *count);
void merge_sort(InterruptEvent events[], InterruptEvent buffer[], int left,
                int right, ComparisonCount *count);
int compare_sorts(InterruptEvent events[], int size, SortCounts *counts);

/* Reused from HW3 */
void init_queue(ReadyQueue *q) { q->front = q->rear = 0; }

int is_empty_queue(const ReadyQueue *q) { return q->front == q->rear; }

int is_full_queue(const ReadyQueue *q) {
  return (q->rear + 1) % MAX_QUEUE_SIZE == q->front;
}

int enqueue(ReadyQueue *q, Context value) {
  if (q == NULL || is_full_queue(q)) {
    return 0;
  }
  q->rear = (q->rear + 1) % MAX_QUEUE_SIZE;
  q->queue[q->rear] = value;
  return 1;
}

Context dequeue(ReadyQueue *q) {
  if (q == NULL || is_empty_queue(q)) {
    printf("QUEUE_ERROR\n");
    exit(1);
  }
  q->front = (q->front + 1) % MAX_QUEUE_SIZE;
  return q->queue[q->front];
}

void init_stack(ContextStack *s) { s->top = -1; }

int is_empty_stack(const ContextStack *s) { return s->top == -1; }

int is_full_stack(const ContextStack *s) {
  return s->top == MAX_STACK_SIZE - 1;
}

int push(ContextStack *s, Context value) {
  if (s == NULL || is_full_stack(s)) {
    return 0;
  }
  s->top++;
  s->stack[s->top] = value;
  return 1;
}

Context pop(ContextStack *s) {
  if (s == NULL || is_empty_stack(s)) {
    printf("STACK_ERROR\n");
    exit(1);
  }
  return s->stack[(s->top)--];
}

void select_process(Scheduler *s) {
  if (s == NULL || s->current.kind != IDLE) {
    return;
  }
  if (!is_empty_queue(&s->ready)) {
    s->current = dequeue(&s->ready);
    s->current.quantum_left = QUANTUM;
  }
}

void start_interrupt(Scheduler *s, InterruptEvent event) {
  if (s == NULL) {
    return;
  }

  if (s->current.kind != IDLE) {
    push(&s->suspended, s->current);
  }
  s->current.kind = INTERRUPT;
  s->current.id = event.id;
  s->current.remaining = event.duration;
  s->current.quantum_left = 0;
}

void finish_tick(Scheduler *s) {
  if (s == NULL) {
    return;
  }
  if (s->current.kind == PROCESS) {

    if (s->current.remaining == 0) {
      s->finished_processes++;
      s->current = IDLE_CONTEXT;
    } else if (s->current.quantum_left == 0 && enqueue(&s->ready, s->current)) {
      s->current = IDLE_CONTEXT;
    }
  } else if (s->current.kind == INTERRUPT && s->current.remaining == 0) {
    s->finished_interrupts++;

    if (is_empty_stack(&s->suspended)) {
      s->current = IDLE_CONTEXT;
    } else {
      s->current = pop(&s->suspended);
    }
  }
}

int execute_tick(Scheduler *s) {
  Context *current = &s->current;
  if ((current->kind != IDLE && current->remaining <= 0) ||
      (current->kind == PROCESS && current->quantum_left <= 0)) {
    return 0;
  }

  if (current->kind != IDLE) {
    current->remaining--;
  }
  s->tick++;
  if (current->kind == PROCESS) {
    current->quantum_left--;
    printf("T%3d P%2d R%2d Q%2d\n", s->tick, current->id, current->remaining,
           current->quantum_left);
  } else if (current->kind == INTERRUPT) {
    printf("T%3d I%2d R%2d\n", s->tick, current->id, current->remaining);
  } else {
    printf("T%3d IDLE\n", s->tick);
  }
  return 1;
}

static int run_scheduler(const Context processes[], int process_count,
                         const InterruptEvent interrupts[],
                         int interrupt_count) {
  Scheduler s = {0};
  int next_interrupt = 0;

  init_queue(&s.ready);
  init_stack(&s.suspended);

  for (int i = 0; i < process_count; i++) {
    if (!enqueue(&s.ready, processes[i])) {
      printf("SIMULATION_ERROR\n");
      return 2;
    }
  }

  while (s.finished_processes < process_count ||
         s.finished_interrupts < interrupt_count) {
    if (s.tick >= MAX_SIMULATION_TICKS) {
      printf("SIMULATION_ERROR\n");
      return 2;
    }

    if (next_interrupt < interrupt_count &&
        interrupts[next_interrupt].arrival_time == s.tick) {
      start_interrupt(&s, interrupts[next_interrupt]);
      next_interrupt++;
    }
    select_process(&s);
    if (!execute_tick(&s)) {
      printf("SIMULATION_ERROR\n");
      return 2;
    }
    finish_tick(&s);
  }

  printf("FINISHED %d INTERRUPTS %d TICKS %d\n", s.finished_processes,
         s.finished_interrupts, s.tick);
  return 0;
}

/* New in HW6 */

static int earlier(int first, int second, ComparisonCount *count) {
  (*count)++;
  return first < second;
}

static void swap_events(InterruptEvent events[], int first, int second) {
  InterruptEvent saved = events[first];
  events[first] = events[second];
  events[second] = saved;
}

void bubble_sort(InterruptEvent events[], int size, ComparisonCount *count) {
  for (int end = size - 1; end > 0; end--) {
    for (int i = 0; i < end; i++) {
      if (earlier(events[i + 1].arrival_time, events[i].arrival_time, count)) {
        swap_events(events, i, i + 1);
      }
    }
  }
}

int same_event(InterruptEvent first, InterruptEvent second) {
  return first.arrival_time == second.arrival_time &&
         first.duration == second.duration && first.id == second.id;
}

static int read_events(InterruptEvent events[], int size) {
  for (int i = 0; i < size; i++) {
    events[i].id = i + 1;
    if (scanf("%d %d", &events[i].arrival_time, &events[i].duration) != 2 ||
        events[i].arrival_time < 0 ||
        events[i].arrival_time > MAX_ARRIVAL_TIME || events[i].duration < 1 ||
        events[i].duration > MAX_DURATION) {
      return 0;
    }

    for (int j = 0; j < i; j++) {
      if (events[i].arrival_time == events[j].arrival_time) {
        return 0;
      }
    }
  }
  return 1;
}

static int sort_and_print(InterruptEvent events[], int size) {
  SortCounts counts;
  if (!compare_sorts(events, size, &counts)) {
    puts("SORT_ERROR");
    return 0;
  }

  for (int i = 0; i < size; i++) {
    printf("%d %d %d\n", events[i].id, events[i].arrival_time,
           events[i].duration);
  }
  printf("QUICK_COMPARISONS %llu\n", counts.quick);
  printf("BUBBLE_COMPARISONS %llu\n", counts.bubble);
  printf("MERGE_COMPARISONS %llu\n", counts.merge);
  return 1;
}

static int run_simulation(void) {
  Context processes[MAX_PROCESSES] = {0};
  InterruptEvent events[MAX_INTERRUPTS] = {0};
  int process_count, interrupt_count;

  if (scanf("%d %d", &process_count, &interrupt_count) != 2 ||
      process_count < 1 || process_count > MAX_PROCESSES ||
      interrupt_count < 0 || interrupt_count > MAX_INTERRUPTS) {
    puts("INPUT_ERROR");
    return 1;
  }

  for (int i = 0; i < process_count; i++) {
    if (scanf("%d", &processes[i].remaining) != 1 ||
        processes[i].remaining < 1 || processes[i].remaining > MAX_DURATION) {
      puts("INPUT_ERROR");
      return 1;
    }
    processes[i].id = i + 1;
    processes[i].kind = PROCESS;
  }

  if (!read_events(events, interrupt_count)) {
    puts("INPUT_ERROR");
    return 1;
  }
  if (!sort_and_print(events, interrupt_count)) {
    return 2;
  }

  return run_scheduler(processes, process_count, events, interrupt_count);
}

static void shuffle_events(InterruptEvent events[], int size) {
  for (int i = size - 1; i > 0; i--) {
    unsigned int choices = (unsigned int)i + 1u;
    unsigned int range = (unsigned int)RAND_MAX + 1u;
    unsigned int limit = range - range % choices;
    unsigned int draw;
    do {
      draw = (unsigned int)rand();
    } while (draw >= limit);
    swap_events(events, i, (int)(draw % choices));
  }
}

static int run_benchmark(void) {
  const int sizes[] = {128, 256, 512, 1024, MAX_SORT_EVENTS};
  const char *orders[] = {"ascending", "descending", "random"};
  InterruptEvent events[MAX_SORT_EVENTS];

  srand(BENCHMARK_SEED);
  puts("Key comparisons (mean per trial)");
  printf("%6s  %-10s  %6s  %12s  %12s  %12s\n", "Size", "Order", "Trials",
         "Quick", "Bubble", "Merge");
  puts("------  ----------  ------  ------------  ------------  ------------");

  for (size_t n = 0; n < sizeof(sizes) / sizeof(sizes[0]); n++) {
    int size = sizes[n];
    if (n > 0) {
      putchar('\n');
    }
    for (int order = 0; order < 3; order++) {
      int trials = order == 2 ? RANDOM_TRIALS : 1;
      SortCounts total = {0};

      for (int trial = 0; trial < trials; trial++) {
        for (int i = 0; i < size; i++) {
          int key = order == 1 ? size - i - 1 : i;
          events[i] = (InterruptEvent){.arrival_time = key,
                                       .id = key + 1,
                                       .duration = key % MAX_DURATION + 1};
        }
        if (order == 2) {
          shuffle_events(events, size);
        }

        SortCounts counts;
        if (!compare_sorts(events, size, &counts)) {
          fputs("SORT_ERROR\n", stderr);
          return 2;
        }
        total.quick += counts.quick;
        total.bubble += counts.bubble;
        total.merge += counts.merge;
      }

      printf("%6d  %-10s  %6d  %12.2f  %12.2f  %12.2f\n", size, orders[order],
             trials, (double)total.quick / trials,
             (double)total.bubble / trials, (double)total.merge / trials);
    }
  }
  return 0;
}

int partition_events(InterruptEvent events[], int left, int right,
                     ComparisonCount *count) {
  int pivot = left;
  int low = left;
  int high = right + 1;

  do {
    do
      low++;
    while (low <= right && earlier(events[low].arrival_time,
                                   events[pivot].arrival_time, count));
    do
      high--;
    while (left <= high && earlier(events[pivot].arrival_time,
                                   events[high].arrival_time, count));

    if (low < high)
      swap_events(events, low, high);
  } while (low < high);

  swap_events(events, pivot, high);
  return high;
}

void quick_sort(InterruptEvent events[], int left, int right,
                ComparisonCount *count) {
  if (left >= right)
    return;

  int pivot = partition_events(events, left, right, count);
  quick_sort(events, left, pivot - 1, count);
  quick_sort(events, pivot + 1, right, count);
}

void merge_events(InterruptEvent events[], InterruptEvent buffer[], int left,
                  int mid, int right, ComparisonCount *count) {
  int index_first = left;     // 첫번째 배열에서 몇 번째를 읽고 있냐
  int index_second = mid + 1; // 두 번째 배열에서 몇 번째 를 읽고 있냐
  int index_buffer = 0;       // 지금 버퍼의 몇 번째 인덱스를 쓸 차례냐

  // 일단 첫번째 배열 or 두번째 배열 중 하나가 버퍼에 다 들어갈 때 까지 배열
  while (index_first <= mid && index_second <= right) {
    if (earlier(events[index_first].arrival_time,
                events[index_second].arrival_time, count)) {
      buffer[index_buffer++] = events[index_first++];
    } else {
      buffer[index_buffer++] = events[index_second++];
    }
  }

  // 남은 배열은 버퍼 끝에 붙이기만 하면 된다
  while (index_first <= mid) {
    buffer[index_buffer++] = events[index_first++];
  }

  while (index_second <= right) {
    buffer[index_buffer++] = events[index_second++];
  }

  // 버퍼를 다시 event로 복사
  for (int i = 0; i < index_buffer; i++) {
    events[left + i] = buffer[i];
  }
}

void merge_sort(InterruptEvent events[], InterruptEvent buffer[], int left,
                int right, ComparisonCount *count) {
  if (left >= right)
    return;

  int mid = (left + right) / 2;
  merge_sort(events, buffer, left, mid, count);
  merge_sort(events, buffer, mid + 1, right, count);
  merge_events(events, buffer, left, mid, right, count);
}

int compare_sorts(InterruptEvent events[], int size, SortCounts *counts) {
  InterruptEvent events_bubble[MAX_SORT_EVENTS];
  InterruptEvent events_merge[MAX_SORT_EVENTS];
  InterruptEvent events_quick[MAX_SORT_EVENTS];
  InterruptEvent buffer[MAX_SORT_EVENTS];

  // event를 각 이벤트 배열에 복사
  for (int i = 0; i < size; i++) {
    events_bubble[i] = events[i];
    events_merge[i] = events[i];
    events_quick[i] = events[i];
  }

  // count 0으로 초기화
  counts->bubble = 0;
  counts->merge = 0;
  counts->quick = 0;

  // 각 정렬 실행
  bubble_sort(events_bubble, size, &counts->bubble);
  merge_sort(events_merge, buffer, 0, size - 1, &counts->merge);
  quick_sort(events_quick, 0, size - 1, &counts->quick);

  // 잘 정렬되었는지 볼까?
  for (int i = 0; i < size; i++) {
    if (!same_event(events_quick[i], events_bubble[i]) ||
        !same_event(events_merge[i], events_bubble[i]))
      return 0;
  }

  // 정렬된 결과를 events에 반영
  for (int i = 0; i < size; i++) {
    events[i] = events_bubble[i];
  }
  return 1;
}

int main(void) {
  int mode;
  if (scanf("%d", &mode) != 1 || (mode != 0 && mode != 1)) {
    puts("INPUT_ERROR");
    return 1;
  }
  return mode == 0 ? run_simulation() : run_benchmark();
}
