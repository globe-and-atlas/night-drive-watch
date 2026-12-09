#include "model.h"
#include <stdio.h>
int scene_phase(int hour,int mode) {
 if(mode>=1 && mode<=3) return mode-1;
 if(hour>=7 && hour<17) return 0;
 if(hour>=17 && hour<19) return 1;
 return 2;
}
bool scene_weather_fresh(int64_t now,int32_t at,int kind) {
 return at>0 && at<=now+300 && now-at<=5400 && kind>=0 && kind<=5;
}
void scene_time(int hour,int minute,int mode,bool system24,char *out,size_t size) {
 bool use24=mode==2 || (mode==0 && system24);
 int shown=use24?hour:(hour%12?hour%12:12);
 snprintf(out,size,"%02d:%02d",shown,minute);
}
