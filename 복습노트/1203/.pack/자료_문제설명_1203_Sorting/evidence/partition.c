#include <stdio.h>
#define SWAP(x, y, t) ( (t)=(x), (x)=(y), (y)=(t) )
static int calls=0, cmps=0, dbg=0;
int partition(int list[], int left, int right){
    int pivot,temp,low,high; low=left; high=right+1; pivot=list[left]; calls++;
    do {
        do low++; while(low<=right && (cmps++, list[low]<pivot));
        do high--; while(high>=left && (cmps++, list[high]>pivot));
        if(low<high) SWAP(list[low],list[high],temp);
        if(dbg){ printf("low=%d high=%d after-if:",low,high); for(int i=0;i<8;i++)printf(" %d",list[i]); printf("\n"); }
    } while(low<high);
    SWAP(list[left],list[high],temp);
    return high;
}
void quick_sort(int list[], int left, int right){
    if(left<right){ int q=partition(list,left,right); quick_sort(list,left,q-1); quick_sort(list,q+1,right); }
}
int main(void){
    int list[8]={6,2,9,4,1,8,3,7}; dbg=1;
    int q=partition(list,0,7);
    printf("final:"); for(int i=0;i<8;i++)printf(" %d",list[i]); printf("  q=%d\n",q);
    dbg=0; calls=0; cmps=0;
    int s[9]={1,2,3,4,5,6,7,8,9}; quick_sort(s,0,8);
    printf("P3 partition calls=%d key comparisons=%d\n",calls,cmps);
    return 0;
}
