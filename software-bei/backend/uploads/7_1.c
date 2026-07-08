#include<stdio.h>

int main(){
	int n,cnt,women,men,limit_m,limit_w,chlidren;
	printf("Input n:");
	scanf("%d",&n);
	
	cnt=0;
	limit_m=n/3;
	limit_w=n/2;
	
	for(men=0;men<=limit_m;men++){
		for(women=0;women<=limit_w;women++){
			chlidren=n-men-women;
			if(men*3+women*2+chlidren*0.5==n){
				printf("men=%d women=%d chilren=%d\n",men,women,chlidren);
				cnt++;
			}
		}
	}
	if(cnt==0){
		printf("None!\n");
	}
	
	return 0;
	
}
