#include "model.h"
#include <assert.h>
#include <string.h>
int main(void) {
 char out[16];
 for(int h=0;h<24;h++)for(int m=0;m<60;m++){
  scene_time(h,m,2,false,out,sizeof(out));
  assert(strlen(out)==5 && out[2]==':');
 }
 scene_time(0,8,1,false,out,sizeof(out));assert(!strcmp(out,"12:08"));
 scene_time(23,59,2,false,out,sizeof(out));assert(!strcmp(out,"23:59"));
 assert(scene_phase(6,0)==2 && scene_phase(7,0)==0);
 assert(scene_phase(17,0)==1 && scene_phase(19,0)==2);
 assert(scene_weather_fresh(10000,4600,3));
 assert(!scene_weather_fresh(10001,4600,3));
 assert(!scene_weather_fresh(10000,0,3));
 return 0;
}
