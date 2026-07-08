#include<stdio.h>
int main(){
    int cs,xs;
    scanf("%d%d",&cs,&xs);
    int x;
    if(cs<(xs+xs*0.1)){
        printf("OK\n");
    }
    else if(cs>=(xs+xs*0.1)){
        x=(cs-xs)*100.0/xs+0.5;
        printf("Exceed %d%%. Ticket 200",x);
    }
    else(cs>=(xs+xs*0.5)){
        x=(cs-xs)*100.0/xs+0.5;
        printf("Exceed %d%%. License Revoked",x);
    }
    return 0;
}